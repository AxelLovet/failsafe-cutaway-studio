"""blender -b -P render_shot.py -- '<json job>'   Renders one shot; existing frames are skipped (resume)."""
import json, os, sys, time, importlib.util
from pathlib import Path
J = json.loads(Path(sys.argv[-1]).read_text(encoding="utf-8"))
sys.path[:0] = [str(Path(__file__).parent), str(Path(J["production_dir"]))]
import bpy, kit
spec = importlib.util.spec_from_file_location("scenes", Path(J["production_dir"]) / "scenes.py")
scenes = importlib.util.module_from_spec(spec); spec.loader.exec_module(scenes)
from events import events

D, out, ctl = J["duration"], Path(J["out"]), Path(J["control_dir"])
n = J["frames"]
s = kit.reset(J["fps"], n, J["width"], J["height"], J["samples"])
s.render.resolution_percentage = J.get("percent", 100)
L = J.get("look") or {}      # cheaper settings for machines without a graphics card
s.eevee.use_raytracing, s.render.use_motion_blur = L.get("raytracing", True), L.get("motion_blur", True)
if L.get("engine") == "CYCLES":
    s.render.engine, s.cycles.device, s.cycles.samples, s.cycles.use_denoising, s.cycles.max_bounces = "CYCLES", "CPU", J["samples"], True, 4
    s.cycles.denoiser, s.render.use_persistent_data = "OPENIMAGEDENOISE", True
getattr(scenes, "shot_" + J["shot"])(D, events(J["shot"], D))
s.frame_set(0); n0 = len(bpy.data.objects); kit.merge_static()
out.mkdir(parents=True, exist_ok=True)
t0 = time.time(); done = 0; sizes = []
print(f"SCENE objects={n0}->{len(bpy.data.objects)}", flush=True)
for f in J.get("only") or range(n):
    dst = out / f"{f:05d}.png"
    if dst.exists() and dst.stat().st_size > 0: continue
    while (ctl / "PAUSE.flag").exists() and not (ctl / "STOP.flag").exists(): time.sleep(.5)
    if (ctl / "STOP.flag").exists(): print("STOPPED"); sys.exit(3)
    s.frame_set(f); tmp = out / f"_tmp{f:05d}.png"; s.render.filepath = str(tmp)
    bpy.ops.render.render(write_still=True); os.replace(tmp, dst); done += 1
    # A wedged GPU context keeps returning the same picture. Baked camera drift makes identical frames impossible otherwise.
    sizes.append((dst, dst.stat().st_size))
    if not J.get("only") and len(sizes) >= 4 and len({z for _, z in sizes[-4:]}) == 1:
        for p, _ in sizes[-4:]: p.unlink()
        print("FROZEN GPU OUTPUT"); sys.exit(5)
print(f"RENDERED {done} frames in {time.time() - t0:.1f}s", flush=True)
