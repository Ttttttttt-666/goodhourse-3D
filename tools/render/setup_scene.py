"""Build the RENDER_SCENE rig inside the already-open house_rendering.blend."""
import bpy
import os
import sys
import math

sys.path.insert(0, r"C:/Users/13750/Desktop/计图大作业二-好房子/tools/render")
import render_lib as RL
import importlib
importlib.reload(RL)

scene = bpy.context.scene

# keep the model untouched but switch off the old preview rig (old suns / comparison cams)
for cn in ("RIG_FINAL",):
    col = bpy.data.collections.get(cn)
    if col:
        col.hide_render = True

rs, cols = RL.ensure_collections(scene)
RL.setup_world(scene)
RL.setup_scene_extras(scene, cols)

for name, pos, target, lens, level in RL.CAMERAS:
    RL.make_camera(cols, name, pos, target, lens, level=level)

RL.fix_glass_materials()
RL.refine_materials()
RL.setup_compositor(scene)
RL.setup_cycles(scene)
devs = RL.setup_gpu()
RL.apply_environment(scene, "day")
RL.apply_lights(scene, "day_ext")

scene.camera = bpy.data.objects["EXT_FRONT"]

# record settings inside the .blend for traceability
txt = bpy.data.texts.get("RENDER_SETTINGS") or bpy.data.texts.new("RENDER_SETTINGS")
txt.clear()
txt.write(
    "Renderer: Cycles 5.3 (OptiX GPU)\n"
    "Devices: %s\n"
    "Final: 1920x1080, samples 128, adaptive 0.02, OIDN denoise\n"
    "Preview: 1280x720, samples 24, adaptive 0.06, OIDN denoise\n"
    "Color: AgX, exposure per environment, sRGB display\n"
    "Compositor: Glare(Fog Glow, threshold 1.2, mix -0.86) -> Bright/Contrast(+4)\n"
    "Environments: Poly Haven CC0 2k HDRIs (clear / overcast / sunset)\n"
    "Cameras: 8 exterior + 8 interior, see docs/render_camera_list.md\n"
    % (devs,)
)

print("CAMERAS", len([o for o in cols["RENDER_CAMERAS"].objects if o.type == "CAMERA"]))
print("LIGHTS", len([o for o in cols["RENDER_LIGHTS"].objects if o.type == "LIGHT"]))
print("BACKDROP", [o.name for o in cols["RENDER_BACKDROP"].objects])
print("INTERIOR_BASE", RL.INTERIOR_LIGHT_BASE)
print("EXPOSURE", scene.view_settings.exposure, "ENGINE", scene.render.engine)

path = r"C:/Users/13750/Desktop/计图大作业二-好房子/blender/house_rendering.blend"
bpy.ops.wm.save_as_mainfile(filepath=path)
print("SAVED", path, os.path.getsize(path))
