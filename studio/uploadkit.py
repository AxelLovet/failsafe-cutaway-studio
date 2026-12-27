"""Folder a human can upload from: python -m studio.uploadkit <production> <lang>. Sends nothing anywhere."""
import json, shutil, sys
from PIL import Image, ImageDraw, ImageFont
from .core import DATA, ROOT, run
from .audio import production

def srt(words):
    t = lambda x: f"{int(x // 3600):02d}:{int(x // 60 % 60):02d}:{int(x % 60):02d},{int(x * 1000 % 1000):03d}"; out, cur = [], []
    for s in words:
        for w in s["words"]:
            cur.append(w)
            if w[0][-1] in ".?!" or len(cur) >= 9: out.append(cur); cur = []
        if cur: out.append(cur); cur = []
    return "\n".join(f"{i}\n{t(c[0][1])} --> {t(c[-1][2] + .15)}\n{' '.join(w[0] for w in c)}\n" for i, c in enumerate(out, 1))

def kit(pid, l, o):
    """Full-quality film, captions, cover."""
    P, O = production(pid), DATA / "output" / pid; o.mkdir(parents=True, exist_ok=True)
    if not json.loads((O / f"{pid}_{l}_final.qc.json").read_text(encoding="utf-8"))["passed"]: raise RuntimeError("quality checks have not passed")
    shutil.copy2(O / f"{pid}_{l}_final.mp4", o / "video.mp4"); (o / "captions.srt").write_text(srt(json.loads((DATA / "cache" / pid / "audio" / f"words_{l}.json").read_text(encoding="utf-8"))), encoding="utf-8")
    fr = sorted(max((DATA / "cache" / pid / "final").glob(P["cover"]["shot"] + "_*"), key=lambda p: p.stat().st_mtime).glob("[0-9]*.png")); im = Image.open(fr[min(P["cover"]["frame"], len(fr) - 1)]).convert("RGB").resize((1080, 1920), Image.LANCZOS); d = ImageDraw.Draw(im)
    for i, x in enumerate(P["cover"]["text"][l]):
        z = 118
        while (f := ImageFont.truetype(str(ROOT / "assets/fonts/ArchivoBlack-Regular.ttf"), z)).getlength(x) > 940: z -= 2
        d.text((540, 1430 + i * 128), x, font=f, fill=((248, 242, 230), (255, 194, 79))[i], anchor="mm", stroke_width=9, stroke_fill=(8, 22, 27))
    im.save(o / "cover.jpg", quality=93)

def build(pid, l):
    """Folder for a manual upload, with a copy under 10 MB."""
    P, M = production(pid), json.loads((ROOT / "productions" / pid / "publishing.json").read_text(encoding="utf-8")); o = DATA / "output" / pid / "upload" / l; kit(pid, l, o)
    v = o / "video.mp4"; dur = float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", v], 30)); rate = int((9.1e6 * 8 / dur - 200e3) / 1000)
    run(["ffmpeg", "-v", "error", "-y", "-i", v, "-c:v", "libsvtav1", "-preset", "5", "-b:v", f"{rate}k", "-pix_fmt", "yuv420p10le", "-svtav1-params", "tune=0", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", o / "video_small.mp4"], 400)
    size = (o / "video_small.mp4").stat().st_size
    if size > 9.9e6: raise SystemExit(f"upload copy too large: {size}")
    m = M[l]
    (o / "texte.txt").write_text(f"TITRE\n{P['title'][l]}\n\nDESCRIPTION\n{m['description']}\n\n{M['ai_disclosure'][l]}\n{' '.join(m['hashtags'][:3])}\n\nREGLAGES\nVisibilité : privée d'abord\nConçue pour les enfants : non\nUtilisation de l'IA : oui\n", encoding="utf-8"); print(o)
if __name__ == "__main__": build(*sys.argv[1:3])
