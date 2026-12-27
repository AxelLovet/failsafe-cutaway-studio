"""Editor: grade, captions, final encode, thumbnails and per-platform packaging."""
import json
from .core import CFG, DATA, LIMITS, ROOT, checkpoint, run
from .audio import production

def ts(t): c = round(t * 100); return f"{c // 360000}:{c // 6000 % 60:02d}:{c // 100 % 60:02d}.{c % 100:02d}"

def groups(words, max_words=3, max_chars=14):
    """Break at punctuation, otherwise into short readable groups."""
    out, cur = [], []
    for w in words:
        if cur and (len(cur) >= max_words or len(" ".join(x[0] for x in cur + [w])) > max_chars): out.append(cur); cur = []
        cur.append(w)
        if w[0][-1] in ".,?!:;" : out.append(cur); cur = []
    if cur: out.append(cur)
    return out

def captions(words_file, out):
    L = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1080", "PlayResY: 1920", "WrapStyle: 2", "ScaledBorderAndShadow: yes", "", "[V4+ Styles]",
         "Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding",
         "Style: W,Archivo Black,88,&H00F2F8FF,&H00F2F8FF,&H00201408,&H90100A04,0,0,0,0,100,100,-1,0,1,6,3,5,90,150,0,1", "", "[Events]",
         "Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text"]
    shots = json.loads(words_file.read_text(encoding="utf-8"))
    for s in shots:
        G = groups(s["words"])
        for i, g in enumerate(G):
            end = min(g[-1][2] + .22, G[i + 1][0][1]) if i + 1 < len(G) else g[-1][2] + .22
            for k, w in enumerate(g):
                a, b = w[1] if k else g[0][1], g[k + 1][1] if k + 1 < len(g) else end
                if b <= a: continue
                tx = " ".join((r"{\c&H4FC2FF&\fscx106\fscy106}" + x[0].upper() + r"{\r}") if j == k else x[0].upper() for j, x in enumerate(g))
                pop = r"\fscx92\fscy92\t(0,70,\fscx100\fscy100)" if k == 0 else ""
                L.append(f"Dialogue: 0,{ts(a)},{ts(b)},W,,0,0,0,,{{\\pos(520,1480){pop}}}{tx}")
    out.write_text("\n".join(L), encoding="utf-8")

def assemble(pid, lang, tl, frames, A, out, pc=100, draft=False):
    checkpoint(); work = out.parent / f"_{out.stem}"; work.mkdir(exist_ok=True); fps = tl["fps"]
    captions(A / f"words_{lang}.json", work / "c.ass")
    esc = lambda p: str(p).replace("\\", "/").replace(":", "\\:")
    inp, lab = [], ""
    for i, s in enumerate(tl["shots"]): inp += ["-framerate", fps, "-i", f"{frames[s['id']]}/%05d.png"]; lab += f"[{i}:v]"
    n = len(tl["shots"]); W, H = CFG["render"]["width"], CFG["render"]["height"]; up = "" if pc == 100 else f",scale={W}:{H}:flags=lanczos"
    # bloom from highlights only, light vignette, fine grain (prevents banding), then captions on top of the grade
    fc = (f"{lab}concat=n={n}:v=1:a=0,format=gbrp{up},split[b][h];[h]scale=iw/4:-2,curves=all='0/0 0.72/0 1/1',gblur=sigma=14,scale={W}:{H}:flags=bilinear,format=gbrp[g];"
          f"[b]format=gbrp[b2];[b2][g]blend=all_mode=screen:all_opacity=0.5,format=gbrp,vignette=PI/5.5,noise=alls=3:allf=t,format=yuv420p,"
          f"ass='{esc(work / 'c.ass')}':fontsdir='{esc(ROOT / 'assets/fonts')}'[v]")
    run(["ffmpeg", "-v", "error", "-y", *inp, "-i", A / f"mix_{lang}.wav", "-filter_complex", fc, "-map", "[v]", "-map", f"{n}:a", "-c:v", "libx264", "-preset", "fast" if draft else "medium",
         "-crf", "23" if draft else str(CFG["render"].get("crf", 17)), "-maxrate", "20M", "-bufsize", "30M", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "256k", "-ar", "48000",
         "-t", f"{tl['duration']:.4f}", "-movflags", "+faststart", "-metadata", f"language={lang}", out], LIMITS["stage_timeout_s"])

PLATFORMS = {   # adapter table: add or remove a platform here
    "youtube_shorts": {"max_s": 180, "title_max": 100, "tags": 3}, "tiktok": {"max_s": 600, "title_max": 150, "tags": 5},
    "instagram_reels": {"max_s": 180, "title_max": 125, "tags": 5}, "facebook_reels": {"max_s": 90, "title_max": 125, "tags": 3}}

def package(pid, tl, outs, dst):
    P = production(pid); meta = json.loads((ROOT / "productions" / pid / "publishing.json").read_text(encoding="utf-8")); items = []
    for l, v in outs.items():
        th = v.with_name(f"{pid}_{l}_cover.jpg"); run(["ffmpeg", "-v", "error", "-y", "-ss", "2.2", "-i", v, "-frames:v", "1", "-q:v", "2", th], 60)
        for k, r in PLATFORMS.items():
            items.append({"platform": k, "lang": l, "video": str(v), "cover": str(th), "title": P["title"][l][:r["title_max"]], "description": meta[l]["description"], "hashtags": meta[l]["hashtags"][:r["tags"]],
                          "duration_ok": tl["duration"] <= r["max_s"], "ai_disclosure": meta["ai_disclosure"][l], "status": "awaiting_owner_approval"})
    dst.write_text(json.dumps({"publishing_enabled": CFG["publishing"]["enabled"], "items": items}, ensure_ascii=False, indent=1), encoding="utf-8")
