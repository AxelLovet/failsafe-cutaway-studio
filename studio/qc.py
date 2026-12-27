"""Independent technical inspector. Works only from the finished MP4 plus the script: it never trusts production logs.
These are objective checks; artistic judgement is a separate review (see .claude/agents/quality-critic.md)."""
import json, re, time
import numpy as np
from .core import CFG, DATA, tx, run
from . import audio

def wer(ref, hyp):
    tok = lambda x: re.findall(r"\w+", " ".join(x).lower())       # l'acier = l + acier, tombez-vous = tombez + vous
    a, b = tok(ref), tok(hyp); d = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        p, d[0] = d[0], i
        for j, y in enumerate(b, 1): p, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, p + (x != y))
    return d[-1] / max(1, len(a))

def color_shift(video, tl, frames):
    """Worst chroma difference between delivered video and rendered frames, sampled mid-shot (top 60%, above captions)."""
    from PIL import Image
    worst = (0., "")
    for s in tl["shots"]:
        k = s["frames"] // 2; a = np.asarray(Image.open(f"{frames[s['id']]}/{k:05d}.png").convert("RGB").resize((54, 96)), float)[:58]
        f = DATA / "cache" / f"qc_{video.stem}_{s['id']}.png"
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{s['start'] + (k + .1) / tl['fps']:.4f}", "-i", video, "-frames:v", "1", "-vf", "scale=54:96", f], 60)
        b = np.asarray(Image.open(f).convert("RGB"), float)[:58]; f.unlink()
        ch = lambda x: np.array([x[..., 0].mean() - x[..., 1].mean(), x[..., 2].mean() - x[..., 1].mean()])
        worst = max(worst, (float(np.abs(ch(a) - ch(b)).max()), s["id"]))
    return worst

def inspect(pid, lang, tl, video, out, draft=False, frames=None):
    R = []; add = lambda n, ok, v, e: R.append({"name": n, "passed": bool(ok), "value": str(v), "expected": e})
    j = json.loads(run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", video], 60)); V = next(s for s in j["streams"] if s["codec_type"] == "video"); A = next(s for s in j["streams"] if s["codec_type"] == "audio")
    r = CFG["render"]; fps = eval(V["r_frame_rate"].replace("/", "*1.0/"), {"__builtins__": {}}); dur = float(j["format"]["duration"])
    add("resolution", (V["width"], V["height"]) == (r["width"], r["height"]), f"{V['width']}x{V['height']}", f"{r['width']}x{r['height']}")
    add("frame rate", abs(fps - r["fps"]) < .01, fps, str(r["fps"])); add("codec", V["codec_name"] == "h264" and V["pix_fmt"] == "yuv420p", f"{V['codec_name']}/{V['pix_fmt']}", "h264/yuv420p")
    add("duration", abs(dur - tl["duration"]) < .1, f"{dur:.2f}s", f"{tl['duration']:.2f}s"); add("A/V length gap", abs(float(V["duration"]) - float(A["duration"])) < .1, f"{abs(float(V['duration']) - float(A['duration'])):.3f}s", "<0.1s")
    lo = run(["ffmpeg", "-hide_banner", "-nostats", "-i", video, "-map", "0:a", "-af", "ebur128=peak=true", "-f", "null", "-"], 120)
    I, TP = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", lo)[-1]), float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", lo)[-1])
    add("loudness", -15.5 <= I <= -12.5, f"{I} LUFS", "-14 ±1.5 LUFS"); add("true peak", TP <= -.9, f"{TP} dBTP", "≤ -0.9 dBTP")
    raw = DATA / "cache" / f"qc_{pid}_{lang}.gray"
    run(["ffmpeg", "-v", "error", "-y", "-i", video, "-map", "0:v", "-vf", "scale=54:96,format=gray", "-f", "rawvideo", raw], 180)
    F = np.fromfile(raw, np.uint8).reshape(-1, 96, 54).astype(float); raw.unlink(); m = F.mean((1, 2)); d = np.abs(np.diff(F, axis=0)).mean((1, 2))
    where = lambda i: next((s["id"] for s in reversed(tl["shots"]) if i / r["fps"] >= s["start"] - .01), tl["shots"][0]["id"])      # name the shot, so a repair can target it
    n = round(tl["duration"] * r["fps"]); add("frame count", abs(len(F) - n) <= 1, len(F), str(n)); add("darkest frame", m.min() > 14, f"{m.min():.1f}/255 ({where(int(m.argmin()))})", ">14")
    still = at = cur = 0
    for i, x in enumerate(d):
        cur = cur + 1 if x < .12 else 0
        if cur > still: still, at = cur, i
    add("longest frozen run", still < 12, f"{still} frames ({where(at)})", "<12")
    cuts = {round(s["start"] * r["fps"]) for s in tl["shots"]}; dm = np.diff(m)
    pops = [i + 1 for i in range(1, len(dm) - 1) if abs(dm[i]) > 14 and dm[i] * dm[i + 1] < 0 and abs(dm[i + 1]) > 14 and not any(abs(i + 1 - c) < 2 for c in cuts)]
    add("single-frame glitches", not pops, [f"{where(i)}@{i}" for i in pops[:5]], "none")
    sg = np.sign(np.where(np.abs(dm) > 20, dm, 0)); w, wi = max(((np.count_nonzero(sg[i:i + r["fps"]]), i) for i in range(len(sg))), default=(0, 0)); add("flash safety", w <= 6, f"{w} large swings/s ({where(wi)})", "≤6 (3 flashes/s)")
    if frames: cs, cw = color_shift(video, tl, frames); add("colour fidelity vs rendered frames", cs < 10, f"{cs:.1f}/255 ({cw})", "<10")
    P = audio.production(pid); heard = audio.asr(video, lang); ref = " ".join(s["vo"][lang] for s in P["shots"]).split()
    e = wer(ref, [t for h in heard for t in h[0].split()]); add("speech intelligibility (ASR WER on final mix)", e <= .30, f"{e:.0%}", "≤30% (numbers/names count as errors)")
    words = [x for s in json.loads((DATA / "cache" / pid / "audio" / f"words_{lang}.json").read_text(encoding="utf-8")) for x in s["words"]]
    import difflib
    off = [abs(words[b.a + k][1] - heard[b.b + k][1]) for b in difflib.SequenceMatcher(None, [audio.norm(x[0]) for x in words], [audio.norm(h[0]) for h in heard], autojunk=False).get_matching_blocks() for k in range(b.size)]
    add("caption sync (median offset)", len(off) > 20 and np.median(off) < .2, f"{np.median(off) * 1000:.0f} ms over {len(off)} words", "<200 ms")
    ver = f"{'draft' if draft else 'final'}"
    with tx() as c:
        c.execute("DELETE FROM qc WHERE production=? AND version=? AND lang=?", (pid, ver, lang))
        c.executemany("INSERT INTO qc(ts,production,version,lang,name,passed,value,expected) VALUES(?,?,?,?,?,?,?,?)", [(time.time(), pid, ver, lang, x["name"], x["passed"], x["value"], x["expected"]) for x in R])
    out.write_text(json.dumps({"video": str(video), "passed": all(x["passed"] for x in R), "checks": R}, ensure_ascii=False, indent=1), encoding="utf-8")
    bad = [x for x in R if not x["passed"]]; print(f"[inspector] {lang}: {len(R) - len(bad)}/{len(R)} passed", *[f"\n   FAIL {b['name']}: {b['value']} (expected {b['expected']})" for b in bad], flush=True)
