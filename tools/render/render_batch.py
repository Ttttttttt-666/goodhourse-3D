"""Background batch renderer.

Usage:
  blender -b blender/house_rendering.blend -P tools/render/render_batch.py -- final E01,E02
  blender -b blender/house_rendering.blend -P tools/render/render_batch.py -- preview all
"""
import bpy
import os
import sys
import json
import time

ROOT = r"C:/Users/13750/Desktop/计图大作业二-好房子"
sys.path.insert(0, ROOT + "/tools/render")
import render_lib as RL

SHOTS = {
    # id:    camera,         env,      lights,       category,   filename
    "E01": ("EXT_FRONT",    "day",    "day_ext",    "exterior", "01_front_daylight"),
    "E02": ("EXT_LEFT45",   "day",    "day_ext",    "exterior", "02_left45_daylight"),
    "E03": ("EXT_RIGHT45",  "day",    "day_ext",    "exterior", "03_right45_daylight"),
    "E04": ("EXT_BACK",     "day",    "day_ext",    "exterior", "04_back_daylight"),
    "E05": ("EXT_SIDE",     "day",    "day_ext",    "exterior", "05_side_daylight"),
    "E06": ("EXT_ENTRY",    "day",    "day_ext",    "exterior", "06_entry_daylight"),
    "E07": ("EXT_AERIAL",   "day",    "day_ext",    "exterior", "07_aerial_daylight"),
    "L01": ("EXT_COURTYARD", "day",   "day_ext",    "landscape", "01_courtyard_daylight"),
    "I09": ("INT_LIVING",   "day",    "day_int",    "interior", "09_living_daylight"),
    "I10": ("INT_DINING",   "day",    "day_int",    "interior", "10_dining_daylight"),
    "I11": ("INT_KITCHEN",  "day",    "day_int",    "interior", "11_kitchen_daylight"),
    "I12": ("INT_BED1",     "day",    "day_int",    "interior", "12_bedroom_daylight"),
    "I13": ("INT_BATH1",    "day",    "day_int",    "interior", "13_bathroom_daylight"),
    "I14": ("INT_STUDY",    "day",    "day_int",    "interior", "14_study_daylight"),
    "I15": ("INT_MASTER",   "day",    "day_int",    "interior", "15_master_daylight"),
    "I16": ("INT_TERRACE",  "day",    "day_int",    "interior", "16_terrace_daylight"),
    "C01": ("EXT_FRONT",    "cloudy", "cloudy_ext", "exterior", "08_front_cloudy"),
    "C02": ("EXT_LEFT45",   "cloudy", "cloudy_ext", "exterior", "09_left45_cloudy"),
    "S01": ("EXT_FRONT",    "sunset", "sunset_ext", "exterior", "10_front_sunset"),
    "S02": ("EXT_LEFT45",   "sunset", "sunset_ext", "exterior", "11_left45_sunset"),
    "S03": ("INT_LIVING",   "sunset", "sunset_int", "interior", "17_living_sunset"),
    "S04": ("EXT_COURTYARD", "sunset", "sunset_ext", "landscape", "02_courtyard_sunset"),
}

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
mode = args[0] if args else "preview"
sel = args[1] if len(args) > 1 else "all"

ids = list(SHOTS) if sel == "all" else [s.strip() for s in sel.split(",") if s.strip()]
unknown = [s for s in ids if s not in SHOTS]
if unknown:
    raise SystemExit("unknown shots: %s" % unknown)

scene = bpy.context.scene
devs = RL.setup_gpu()
RL.apply_quality(scene, mode)
scene.render.use_persistent_data = True

log_path = os.path.join(ROOT, "renders", "render_log.jsonl")
os.makedirs(os.path.dirname(log_path), exist_ok=True)

for sid in ids:
    cam_name, env, lights, category, fname = SHOTS[sid]
    cfg = RL.apply_environment(scene, env)
    RL.apply_lights(scene, lights)
    cam = bpy.data.objects[cam_name]
    scene.camera = cam
    if mode == "preview":
        out = os.path.join(ROOT, "renders", "preview", sid + "_" + env + ".png")
    else:
        out = os.path.join(ROOT, "renders", category, fname + ".png")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    scene.render.filepath = out

    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    dt = time.time() - t0
    ok = os.path.exists(out) and os.path.getsize(out) > 1000
    rec = {
        "shot": sid, "camera": cam_name, "env": env, "lights": lights,
        "mode": mode, "resolution": [scene.render.resolution_x, scene.render.resolution_y],
        "samples": scene.cycles.samples, "adaptive": scene.cycles.adaptive_threshold,
        "denoiser": scene.cycles.denoiser, "exposure": round(scene.view_settings.exposure, 3),
        "seconds": round(dt, 1), "output": out, "bytes": os.path.getsize(out) if ok else 0,
        "ok": ok, "device": "GPU OptiX" if scene.cycles.device == "GPU" else "CPU",
    }
    with open(log_path, "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    print("DONE %s %.1fs %s" % (sid, dt, out), flush=True)

print("BATCH COMPLETE", len(ids), flush=True)
