"""Executive producer: runs a production end to end, resumable, budgeted, stoppable.
python -m studio.pipeline <production> [--draft] [--workers N]"""
import argparse, json, re, shutil, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from .core import CFG, DATA, LIMITS, ROOT, Stopped, checkpoint, digest, tx
from . import audio, edit, qc, render

AGENTS = json.loads((ROOT / "studio/agents.json").read_text(encoding="utf-8"))
OWNER = {st: a["id"] for a in AGENTS for st in a.get("stages", [])}

def pause(seconds):
    """Wait before a retry, still obeying STOP."""
    end = time.time() + seconds
    while time.time() < end: checkpoint(); time.sleep(.2)

def step(prod, stage, key, inputs, output, fn):
    """Run fn once per distinct input; retry within limits; record who did what, how long, at what cost."""
    checkpoint(); tid, h, ag = f"{prod}/{stage}/{key}", digest(inputs), OWNER[stage]
    with tx() as c:
        r = c.execute("SELECT * FROM tasks WHERE id=?", (tid,)).fetchone()
        if r and r["status"] == "done" and r["input_hash"] == h and output.exists(): return False
        n = r["attempts"] if r and r["input_hash"] == h and r["status"] != "done" else 0
        c.execute("INSERT OR REPLACE INTO tasks(id,production,stage,agent,status,input_hash,attempts,started) VALUES(?,?,?,?,?,?,?,?)", (tid, prod, stage, ag, "running", h, n, time.time()))
    for attempt in range(1, LIMITS["max_attempts_per_task"] + 1):
        t0, status, err = time.time(), "done", None
        with tx() as c: c.execute("UPDATE tasks SET status='running' WHERE id=?", (tid,))
        try: fn()
        except Stopped as e: status, err = "interrupted", str(e)
        except Exception as e: status, err = "failed", str(e)[-1500:]
        if status == "done" and not output.exists(): status, err = "failed", f"no output: {output}"
        dt = time.time() - t0
        with tx() as c:
            c.execute("UPDATE tasks SET status=?,attempts=attempts+1,finished=?,seconds=?,error=? WHERE id=?", (status, time.time(), dt, err, tid))
            c.execute("INSERT INTO runs(task,agent,status,started,seconds,cost_chf,error) VALUES(?,?,?,?,?,0,?)", (tid, ag, status, t0, dt, err))
        if status == "done": print(f"[{ag}] {tid} {dt:.1f}s", flush=True); return True
        if status == "interrupted": raise Stopped(err)
        print(f"[{ag}] {tid} attempt {attempt} FAILED: {err[-300:]}", flush=True)
        if attempt < LIMITS["max_attempts_per_task"]: pause(LIMITS["retry_wait_s"] * attempt)
    raise RuntimeError(f"{tid}: {err}")

class QualityError(RuntimeError):
    """The film exists but its measurements are not acceptable."""

def failures(pid, lang="en", tag="final"):
    """Checks that did not pass on the last inspected file."""
    return [c for c in json.loads((DATA / "output" / pid / f"{pid}_{lang}_{tag}.qc.json").read_text(encoding="utf-8"))["checks"] if not c["passed"]]

def fact_gate(pid):
    """No claim may ship without a source, and every shot must reference only declared claims."""
    P = audio.production(pid)
    for k, c in P["claims"].items():
        if not c["sources"] or c["confidence"] not in ("medium", "high"): raise RuntimeError(f"claim {k} is not sufficiently sourced")
    for s in P["shots"]:
        if set(s["claims"]) - set(P["claims"]): raise RuntimeError(f"shot {s['id']} uses an undeclared claim")
        if set(s["vo"]) != set(P["languages"]): raise RuntimeError(f"shot {s['id']} lacks a language")
        if any(ch.isdigit() for t in s["vo"].values() for ch in t) and not s["claims"]: raise RuntimeError(f"shot {s['id']} states a number without a claim")

def produce(pid, draft=False, workers=2):
    P, pdir, work = audio.production(pid), ROOT / "productions" / pid, DATA / "cache" / pid
    work.mkdir(parents=True, exist_ok=True); A, src = work / "audio", lambda n: ROOT / "studio" / n
    pc, smp = (25, CFG["render"].get("trial_samples", 8)) if draft else (CFG["render"].get("percent", 100), CFG["render"]["samples"]); tag = "draft" if draft else "final"; hold = CFG["render"].get("draft_hold", 1) if draft else 1
    ok = work / "facts.ok"
    step(pid, "facts", "gate", [P["claims"], [s["claims"] for s in P["shots"]]], ok, lambda: (fact_gate(pid), ok.write_text("ok")))
    tf = work / "timeline.json"; script = [P["shots"], P["languages"]]
    step(pid, "timeline", "all", [script, CFG["render"]["fps"]], tf, lambda: tf.write_text(json.dumps(audio.timeline(pid), indent=1)))
    tl = json.loads(tf.read_text())
    shared = [src("soundbank.py")] if "soundbank" in (pdir / "sound.py").read_text(encoding="utf-8") else []
    for l in P["languages"]:
        step(pid, "sound", l, [tl, script, src("audio.py"), pdir / "events.py", pdir / "sound.py"] + shared, A / f"mix_{l}.wav", lambda: audio.mix(pid, l, tl, A))
    def shot(s):
        d = shot_dir(pid, s, tag, pc, smp); h = d.name; mark = d / "done"
        def go():
            only = sorted({*range(0, s["frames"], hold), s["frames"] - 1}) if hold > 1 else None
            if len(list(d.glob("[0-9]*.png"))) < s["frames"]: render.render(render.job(pid, s["id"], s["duration"], d, only, pc, smp, draft), DATA / "cache" / f"render_{s['id']}.log")
            for f in range(s["frames"]) if only else ():      # each drawing is held, as in hand-drawn animation
                if not (d / f"{f:05d}.png").exists(): shutil.copyfile(d / f"{f - f % hold:05d}.png", d / f"{f:05d}.png")
            bad = render.drop_frozen(d)
            if bad: raise RuntimeError(f"{bad} frozen frames dropped, will re-render")
            n = len(list(d.glob("[0-9]*.png")))
            if n != s["frames"]: raise RuntimeError(f"{n}/{s['frames']} frames")
            mark.write_text(str(n))
        step(pid, "render", f"{tag}-{s['id']}", [h], mark, go); return s["id"], str(d)
    with ThreadPoolExecutor(min(workers, LIMITS["max_render_workers"])) as ex: frames = dict(ex.map(shot, sorted(tl["shots"], key=lambda s: -s["frames"])))
    pixels = {k: frames_digest(d) for k, d in frames.items()}      # content, not path: re-rendered frames must trigger a new edit
    outs = {}; O = DATA / "output" / pid; O.mkdir(parents=True, exist_ok=True)
    def lang(l):
        v = O / f"{pid}_{l}_{tag}.mp4"
        step(pid, "edit", f"{tag}-{l}", [pixels, tl, digest(A / f"mix_{l}.wav"), src("edit.py")], v, lambda: edit.assemble(pid, l, tl, frames, A, v, pc, draft))
        q = O / f"{pid}_{l}_{tag}.qc.json"
        step(pid, "qc", f"{tag}-{l}", [digest(v), src("qc.py")], q, lambda: qc.inspect(pid, l, tl, v, q, draft, frames)); outs[l] = v
    with ThreadPoolExecutor(2) as ex: list(ex.map(lang, P["languages"]))
    if not draft:
        bad = {l: failures(pid, l, tag) for l in P["languages"] if failures(pid, l, tag)}      # a failed film is never packaged
        if bad: raise QualityError("; ".join(f"{l} {c['name']}: {c['value']} (expected {c['expected']})" for l, cs in bad.items() for c in cs))
        pk = O / "package.json"; step(pid, "package", "all", [P, pdir / "publishing.json", [digest(v) for v in outs.values()], src("edit.py")], pk, lambda: edit.package(pid, tl, outs, pk))
    return outs

def soften_ending(pid):
    """Films written before the longer ending was the rule get it too; only their last shot is rendered again."""
    f = ROOT / "productions" / pid / "production.json"; P = json.loads(f.read_text(encoding="utf-8"))
    if P["shots"][-1]["pad"] < 1.6: P["shots"][-1]["pad"] = 1.6; f.write_text(json.dumps(P, ensure_ascii=False, indent=1), encoding="utf-8"); print("[timekeeper] longer ending", flush=True)

def time_shots(pid):
    """Shot lengths for the machines that render, always from the current script: a corrected pause must reach them too."""
    f = DATA / "cache" / pid / "timeline.json"; f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(audio.timeline(pid), indent=1))

def shot_dir(pid, s, tag, pc, smp):
    """Where the frames of a shot live; the name is a fingerprint of everything that shapes the picture, equal on every machine."""
    pdir, src = ROOT / "productions" / pid, lambda n: ROOT / "studio/blender" / n; fx = [src("fx.py")] if "from fx import" in (pdir / "scenes.py").read_text(encoding="utf-8") else []; look = CFG["render"].get("trial_look", CFG["render"].get("look")) if tag == "draft" else CFG["render"].get("look")
    h = digest([s["duration"], shot_source(pdir / "scenes.py", s["id"]), pc, smp, *([look] if look else [])], audio.events_fn(pid)(s["id"], s["duration"]), src("kit.py"), *fx)
    return DATA / "cache" / pid / tag / f"{s['id']}_{h}"

def render_part(pid, i, n):
    """Part i of n (from 0) of the final film, so several machines can share the work. Finished frames are skipped."""
    tl = json.loads((DATA / "cache" / pid / "timeline.json").read_text()); total = sum(s["frames"] for s in tl["shots"]); a, b = total * i // n, total * (i + 1) // n; at = 0; r = CFG["render"]; pc = r.get("percent", 100)
    for s in tl["shots"]:
        fr = [f for f in range(s["frames"]) if a <= at + f < b]; at += s["frames"]; d = shot_dir(pid, s, "final", pc, r["samples"])
        for k in range(3):
            todo = [f for f in fr if not (d / f"{f:05d}.png").exists()]
            if not todo: break
            t0 = time.time()
            try: render.render(render.job(pid, s["id"], s["duration"], d, todo, pc, r["samples"]), DATA / "cache" / f"part_{s['id']}.log")
            except Stopped: raise
            except (RuntimeError, TimeoutError) as e: print(f"[renderer] {s['id']} attempt {k + 1}: {str(e)[-300:]}", flush=True)
            print(f"[renderer] {s['id']} {len(todo)} frames {time.time() - t0:.0f}s", flush=True)
        else:
            if any(not (d / f"{f:05d}.png").exists() for f in fr): raise RuntimeError(f"{s['id']}: frames missing")

def frames_digest(folder):
    """Fingerprint of a frame sequence from names, sizes and write times (fast even for thousands of files)."""
    return digest([(p.name, p.stat().st_size, p.stat().st_mtime_ns) for p in sorted(Path(folder).glob("[0-9]*.png"))])

def shot_source(path, shot):
    """A shot's own function, the module-level code, and only the helpers it reaches: other edits do not re-render it."""
    head, *parts = path.read_text(encoding="utf-8").split("\ndef "); fns = {p.split("(")[0]: p for p in parts}
    seen, todo = set(), [f"shot_{shot}"]
    while todo:
        n = todo.pop()
        if n in seen or n not in fns: continue
        seen.add(n); todo += [k for k in fns if re.search(rf"\b{re.escape(k)}\b", fns[n])]
    return [head] + [fns[n].rstrip() for n in sorted(seen)]

if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("production"); a.add_argument("--draft", action="store_true"); a.add_argument("--workers", type=int, default=2); a = a.parse_args()
    t = time.time()
    try: print({k: str(v) for k, v in produce(a.production, a.draft, a.workers).items()}, f"{time.time() - t:.0f}s")
    except Stopped as e: print("INTERRUPTED:", e); raise SystemExit(3)
    except QualityError as e: print("QUALITY FAILED:", e); raise SystemExit(2)
