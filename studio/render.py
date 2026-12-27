"""Director of photography: turns a shot into frames through a headless Blender child."""
import json
from pathlib import Path
from .core import CFG, DATA, LIMITS, ROOT, checkpoint, check_resources, run

def job(prod, shot, duration, out, only=None, percent=100, samples=None, trial=False):
    r = CFG["render"]
    return {"production_dir": str(ROOT / "productions" / prod), "shot": shot, "duration": duration, "frames": round(duration * r["fps"]),
            "fps": r["fps"], "width": r["width"], "height": r["height"], "samples": samples or r["samples"], "percent": percent,
            "out": str(out), "control_dir": str(DATA), "only": only, "look": r.get("trial_look", r.get("look")) if trial else r.get("look")}

def drop_frozen(folder, threshold=.02, run_length=3):
    """Delete everything from the first run of identical frames, so a retry renders them again. Returns how many were dropped."""
    import numpy as np
    from PIL import Image
    files = sorted(Path(folder).glob("[0-9]*.png")); prev, same = None, 0
    for i, f in enumerate(files):
        a = np.asarray(Image.open(f).convert("L").resize((54, 96)), float)
        same = same + 1 if prev is not None and np.abs(a - prev).mean() < threshold else 0; prev = a
        if same >= run_length:
            for g in files[i - same + 1:]: g.unlink()
            return len(files) - (i - same + 1)
    return 0

def render(j, log=None):
    checkpoint(); check_resources()
    p = DATA / "cache" / "jobs"; p.mkdir(parents=True, exist_ok=True)
    f = p / f"{j['shot']}_{j['percent']}.json"; f.write_text(json.dumps(j), encoding="utf-8")
    back = (CFG["render"].get("look") or {}).get("backend")
    return run([CFG["blender"], "-b", *(["--gpu-backend", back] if back else []), "--factory-startup", "--python-exit-code", "7", "-P", ROOT / "studio/blender/render_shot.py", "--", f], LIMITS["render_timeout_s"], log,
               lambda: sum(1 for _ in Path(j["out"]).glob("[0-9]*.png")), LIMITS["render_stall_s"])
