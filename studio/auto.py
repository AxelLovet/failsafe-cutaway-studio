"""From nothing to a Short ready to publish, unattended:  python -m studio.auto [--count N] [--topic "..."] [--status]
Run it again after any interruption: it continues the unfinished episode. It never publishes.
Exit codes: 0 ready, 1 failed, 2 already running, 3 stopped by the owner, 4 an agent sign-in or quota is missing."""
import argparse, json, os, re, shutil, sys, time, traceback
from .core import CFG, DATA, Stopped, checkpoint, digest, run, tx
from . import author, llm, pipeline, uploadkit
from .author import PROD, Rejected, statuses, write

A = CFG["auto"]
def lock():
    """One studio at a time. The system releases the lock even after a crash."""
    DATA.mkdir(parents=True, exist_ok=True); f = open(DATA / "auto.lock", "a+"); f.seek(0)
    try:
        if os.name == "nt": import msvcrt; msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
        else: import fcntl; fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError: f.close(); return None
    return f

def tie_children():
    """If this process dies, however brutally, Windows ends Blender and FFmpeg too: no orphan keeps writing into an episode that resumes."""
    if os.name != "nt": return
    import win32api, win32job
    j = win32job.CreateJobObject(None, ""); i = win32job.QueryInformationJobObject(j, win32job.JobObjectExtendedLimitInformation); i["BasicLimitInformation"]["LimitFlags"] |= win32job.JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
    win32job.SetInformationJobObject(j, win32job.JobObjectExtendedLimitInformation, i); win32job.AssignProcessToJobObject(j, win32api.GetCurrentProcess())
    j.Detach()      # the system closes it when the process ends; closing it ourselves would kill us before the exit code is set

def update(pid, **k):
    p = PROD / pid / "status.json"; s = json.loads(p.read_text(encoding="utf-8")); s.update(k, updated=time.strftime("%Y-%m-%d %H:%M")); write(p, s); return s

def deliver(pid):
    """Assemble the complete folder aside and move it into place in one step, so 'ready' is never half true."""
    P = json.loads((PROD / pid / "production.json").read_text(encoding="utf-8")); M = json.loads((PROD / pid / "publishing.json").read_text(encoding="utf-8")); O = DATA / "output" / pid; t, dst = O / "_ready", O / "ready"
    shutil.rmtree(t, ignore_errors=True); t.mkdir(parents=True); uploadkit.kit(pid, "en", t); h = digest(t / "video.mp4")
    for m in (DATA / "output").glob("*/ready/metadata.json"):
        x = json.loads(m.read_text(encoding="utf-8"))
        if x["id"] != pid and x["fingerprint"] == h: raise Rejected(f"same video as {x['id']}")
    write(t / "metadata.json", {"id": pid, "fingerprint": h, "title": P["title"]["en"], "description": f"{M['en']['description']}\n\n{M['ai_disclosure']['en']}\n{' '.join(M['en']['hashtags'][:3])}"[:4900], "tags": [x.lstrip("#") for x in M["en"]["hashtags"]], "language": "en", "category": "27",
          "made_for_kids": False, "synthetic_media": True, "files": {"video": "video.mp4", "captions": "captions.srt", "cover": "cover.jpg"}, "created": time.strftime("%Y-%m-%dT%H:%M:%S")})
    run(["ffmpeg", "-v", "error", "-y", "-i", t / "video.mp4", "-vf", "fps=1/2,scale=216:-2,tile=8x4", "-frames:v", "1", "-q:v", "4", PROD / pid / "preview.jpg"], 120)      # one look from anywhere, without downloading the film
    if dst.exists(): shutil.rmtree(dst)
    t.rename(dst); return dst

def reject(pid, why):
    """A refused episode leaves nothing that could be mistaken for a film to publish."""
    update(pid, state="rejected", reason=why[:500]); shutil.rmtree(DATA / "output" / pid / "ready", ignore_errors=True); clean(pid)

def clean(pid):
    """Rendered frames take gigabytes and can be rebuilt; keep the film, script, scenes and the small review sheets."""
    for d in (DATA / "cache" / pid / "stills").glob("*/"): shutil.rmtree(d, ignore_errors=True)
    for n in ("draft", "final"): shutil.rmtree(DATA / "cache" / pid / n, ignore_errors=True)

def episode(pid, stage=None):
    s = statuses()[pid]; print(f"=== {pid}: {s['subject']}", flush=True)
    if s.get("step") not in ("scenes", "film", "final", "deliver"): author.make_script(pid, s); s = update(pid, step="scenes")
    if s["step"] == "scenes": author.build_scenes(pid); s = update(pid, step="film")
    if s["step"] == "film": author.draft_film(pid); s = update(pid, step="final")
    if stage == "author": pipeline.soften_ending(pid); pipeline.time_shots(pid); return pid      # other machines render, then stage "finish" takes over
    if s["step"] == "final": pipeline.soften_ending(pid); author.final_film(pid); s = update(pid, step="deliver")
    d = deliver(pid); update(pid, state="ready", step="done", ready_at=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), film=os.environ.get("GITHUB_RUN_ID", "")); clean(pid); return d

def next_episode(wish=None):
    """Finish what was started first; give up on a topic that keeps failing; otherwise start a new one."""
    w = waiting()      # same choice as the machines that render
    if w and statuses()[w]["resumes"] < A["max_resumes"]: return w
    for pid, s in sorted(statuses().items(), key=lambda x: x[1].get("created", "")):      # oldest first
        if s.get("origin") == "auto" and s["state"] == "working":
            if s["resumes"] < A["max_resumes"]: return pid
            reject(pid, f"failed {s['resumes']} times: {s.get('reason', '')}")
    return author.pick_topic(wish)

def waiting():
    """The episode whose scenes are accepted and whose final film is still missing."""
    return next((p for p, s in statuses().items() if s.get("origin") == "auto" and s["state"] == "working" and s.get("step") in ("final", "deliver")), None)

def finish():
    """Cloud, last stage: one attempt on the rendered episode, never a new topic."""
    pid = waiting()
    if not pid: raise RuntimeError("no episode is waiting for its final film")
    try: return episode(pid)
    except Rejected as e: reject(pid, str(e)); raise RuntimeError(f"{pid} rejected: {e}")
    except (Stopped, KeyboardInterrupt): raise
    except Exception as e: n = statuses()[pid]["resumes"] + 1; update(pid, resumes=n, reason=f"{type(e).__name__}: {e}"[:500]); raise

def systemic(pid, why):
    """Did another episode fail in exactly the same way in the last 12 hours? Then the studio is broken, not the topic."""
    same = lambda p, t: re.sub(r"^failed \d+ times: ", "", t or "").replace(p, "")[:200]; recent = lambda s: time.time() - time.mktime(time.strptime(s["updated"], "%Y-%m-%d %H:%M")) < 12 * 3600
    return any(p != pid and s.get("updated") and recent(s) and same(p, s.get("reason")) == same(pid, why) for p, s in statuses().items())

def one(wish=None, stage=None):
    refused = 0
    while True:
        checkpoint(); pid = next_episode(wish)
        try: return episode(pid, stage)
        except (Stopped, llm.NoProvider, KeyboardInterrupt): raise       # not the topic's fault: same state next time
        except Rejected as e:
            refused += 1; wish = None; reject(pid, str(e)); print(f"--- {pid} rejected: {e}", flush=True)
            if refused >= A["max_topics"]: raise RuntimeError(f"{refused} topics rejected in a row, last: {e}")
        except Exception as e:
            why = f"{type(e).__name__}: {e}"[:500]
            if systemic(pid, why): print(traceback.format_exc()[-1200:], flush=True); raise RuntimeError(f"the studio itself is broken, no topic is to blame: {why}")
            n = statuses()[pid]["resumes"] + 1; update(pid, resumes=n, reason=why); print(f"--- {pid} failed ({n}/{A['max_resumes']}): {traceback.format_exc()[-1200:]}", flush=True)

def main():
    a = argparse.ArgumentParser(description=__doc__); a.add_argument("--count", type=int, default=1); a.add_argument("--topic"); a.add_argument("--status", action="store_true"); a.add_argument("--stage", choices=("author", "finish")); a.add_argument("--render-part", metavar="I/N"); a = a.parse_args()
    if a.status:
        for k, s in statuses().items(): print(f"{s['state']:10} {k:34} {s.get('step', ''):8} {s.get('youtube_id') or s.get('reason', '')[:90]}")
        return 0
    if a.render_part: pipeline.render_part(waiting(), *map(int, a.render_part.split("/"))); return 0
    held = lock()
    if not held: print("the studio is already running"); return 2
    tie_children()
    try:
        if a.stage: print("DONE:", finish() if a.stage == "finish" else one(a.topic, a.stage), flush=True); return 0
        for i in range(a.count): print("READY:", one(a.topic if i == 0 else None), flush=True)
        return 0
    except Stopped as e: print("STOPPED:", e); return 3
    except llm.NoProvider as e: print("AGENT NEEDED:", e); return 4
    except Exception as e: print("FAILED:", e); return 1
    finally: held.close()
if __name__ == "__main__": sys.exit(main())
