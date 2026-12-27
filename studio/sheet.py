"""python -m studio.sheet <video> [fps] [cols]: contact sheet for visual review."""
import sys
from pathlib import Path
from .core import DATA, run
v = Path(sys.argv[1]); fps = sys.argv[2] if len(sys.argv) > 2 else "2"; c = int(sys.argv[3]) if len(sys.argv) > 3 else 13
o = DATA / "cache" / f"sheet_{v.stem}.jpg"; run(["ffmpeg", "-v", "error", "-y", "-i", v, "-vf", f"fps={fps},scale=184:-1,tile={c}x6", "-frames:v", "1", "-q:v", "3", o], 90); print(o)
