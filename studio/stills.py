"""Look-dev: python -m studio.stills <production> <shot[,shot]> [percent]  -> contact sheet of 4 moments per shot."""
import json, sys, shutil
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
from .core import DATA, ROOT
from .render import job, render
def duration(prod, shot):
    """Real shot length once the timeline exists, otherwise the estimate in production.json."""
    f = DATA / "cache" / prod / "timeline.json"
    if f.exists():
        d = {s["id"]: s["duration"] for s in json.loads(f.read_text())["shots"]}
        if shot in d: return d[shot]
    return next(s.get("estimate", 4) for s in json.loads((ROOT / "productions" / prod / "production.json").read_text(encoding="utf-8"))["shots"] if s["id"] == shot)
def sheet(prod, shot, pc):
    out = DATA / "cache" / "stills" / shot; shutil.rmtree(out, ignore_errors=True)
    T = duration(prod, shot); n = round(T * 24); fr = [round(n * k) for k in (.04, .42, .68, .93)]
    print(shot, [l for l in render(job(prod, shot, T, out, fr, pc, 12)).splitlines() if l.startswith(("SCENE", "REND"))])
    im = [Image.open(out / f"{f:05d}.png").convert("RGB") for f in fr]; w, h = im[0].size
    s = Image.new("RGB", (w * 4, h)); [s.paste(i, (k * w, 0)) for k, i in enumerate(im)]; s.save(DATA / "cache" / "stills" / f"{shot}.jpg", quality=90)
if __name__ == "__main__":
    pc = int(sys.argv[3]) if len(sys.argv) > 3 else 45
    with ThreadPoolExecutor(2) as ex:
        for f in [ex.submit(sheet, sys.argv[1], s, pc) for s in sys.argv[2].split(",")]:
            try: f.result()
            except Exception as e: print("FAIL", str(e)[-900:])
