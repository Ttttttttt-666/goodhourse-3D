"""Archviz render rig for the imported index.glb model (Blender 5.3).

Run inside Blender:
    exec(open(r".../tools/render/rig.py").read())
"""
import bpy
import math
import os
from mathutils import Vector

ROOT = r"C:/Users/13750/Desktop/计图大作业二-好房子"
HDRI = {
    "day": ROOT + "/assets/hdri/kloofendal_43d_clear_puresky_2k.hdr",
    "cloudy": ROOT + "/assets/hdri/kloofendal_overcast_puresky_2k.hdr",
    "sunset": ROOT + "/assets/hdri/kiara_8_sunset_2k.hdr",
}
ENV_CFG = {
    "day": dict(strength=0.9, rot=0.0, exposure=0.0,
                sun_dir=(16, 20, -18), sun_energy=4.2, sun_angle=0.9,
                sun_color=(1.0, 0.96, 0.90), fill=0.35),
    "cloudy": dict(strength=1.35, rot=0.0, exposure=0.15,
                   sun_dir=(10, 16, -24), sun_energy=0.7, sun_angle=45.0,
                   sun_color=(0.92, 0.96, 1.0), fill=0.55),
    "sunset": dict(strength=1.0, rot=2.35, exposure=0.0,
                   sun_dir=(24, 10, -4.5), sun_energy=3.0, sun_angle=1.0,
                   sun_color=(1.0, 0.55, 0.28), fill=0.25),
}

COLL = {}


def col(name):
    c = bpy.data.collections.get(name)
    if not c:
        c = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(c)
    return c


def clear_rig():
    for name in ("RIG_CAMERAS", "RIG_LIGHTS", "RIG_HELPERS"):
        c = bpy.data.collections.get(name)
        if c:
            for o in list(c.objects):
                bpy.data.objects.remove(o, do_unlink=True)
    keep = bpy.data.collections.get("RIG_INTERIOR")
    for o in list(bpy.data.objects):
        if o.type in {"CAMERA", "LIGHT"}:
            if keep and o.name in keep.objects:
                continue
            bpy.data.objects.remove(o, do_unlink=True)


def setup_render(scene=None, samples=64, res=(960, 640), use_gpu=True):
    scene = scene or bpy.context.scene
    scene.render.engine = "CYCLES"
    cy = scene.cycles
    cy.samples = samples
    cy.use_denoising = True
    cy.denoiser = "OPENIMAGEDENOISE"
    cy.use_adaptive_sampling = True
    cy.adaptive_threshold = 0.02
    cy.max_bounces = 8
    cy.diffuse_bounces = 3
    cy.glossy_bounces = 3
    cy.transmission_bounces = 8
    cy.transparent_max_bounces = 12
    cy.caustics_reflective = False
    cy.caustics_refractive = False
    cy.blur_glossy = 0.3
    cy.device = "GPU" if use_gpu else "CPU"
    if use_gpu:
        try:
            prefs = bpy.context.preferences.addons["cycles"].preferences
            prefs.compute_device_type = "OPTIX"
            prefs.get_devices()
            for d in prefs.devices:
                d.use = True
            print("GPU devices:", [(d.name, d.type, d.use) for d in prefs.devices])
        except Exception as e:
            print("GPU setup failed, CPU fallback:", e)
            cy.device = "CPU"
    scene.render.resolution_x, scene.render.resolution_y = res
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = False
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.image_settings.color_depth = "16"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure = 0.0
    scene.render.use_persistent_data = True
    print("cycles", scene.render.engine, cy.device, "samples", samples)


def setup_world(scene=None, env="day"):
    scene = scene or bpy.context.scene
    cfg = ENV_CFG[env]
    w = bpy.data.worlds.get("W_ARCHVIZ") or bpy.data.worlds.new("W_ARCHVIZ")
    scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld"); out.location = (600, 0)
    bg = nt.nodes.new("ShaderNodeBackground"); bg.name = "BG"; bg.location = (400, 0)
    envn = nt.nodes.new("ShaderNodeTexEnvironment"); envn.name = "ENV"; envn.location = (150, 0)
    mp = nt.nodes.new("ShaderNodeMapping"); mp.name = "MAP"; mp.location = (-80, 0)
    tc = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-300, 0)
    nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], envn.inputs["Vector"])
    nt.links.new(envn.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    img = bpy.data.images.load(HDRI[env], check_existing=True)
    envn.image = img
    mp.inputs["Rotation"].default_value = (0, 0, math.radians(cfg["rot"]))
    bg.inputs["Strength"].default_value = cfg["strength"]
    # sun
    s = bpy.data.lights.new("SUN_KEY", "SUN")
    s.energy = cfg["sun_energy"]
    s.angle = math.radians(cfg["sun_angle"])
    s.color = cfg["sun_color"]
    so = bpy.data.objects.new("SUN_KEY", s)
    col("RIG_LIGHTS").objects.link(so)
    d = Vector(cfg["sun_dir"]).normalized()
    so.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    # soft sky fill from the opposite side
    f = bpy.data.lights.new("SKY_FILL", "AREA")
    f.shape = "DISK"; f.size = 18
    f.energy = 900 * cfg["fill"]
    f.color = (0.80, 0.88, 1.0)
    fo = bpy.data.objects.new("SKY_FILL", f)
    col("RIG_LIGHTS").objects.link(fo)
    fo.location = (-12, -14, 12)
    fo.rotation_euler = (Vector((0, 0, 4)) - fo.location).to_track_quat("-Z", "Y").to_euler()
    scene.view_settings.exposure = cfg["exposure"]
    scene["render_env"] = env
    return w


def camera(name, loc, target, lens=35.0, ortho=None, shift_y=0.0, shift_x=0.0):
    c = bpy.data.collections.get("RIG_CAMERAS") or col("RIG_CAMERAS")
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.sensor_width = 36
    cd.sensor_fit = "HORIZONTAL"
    cd.shift_y = shift_y
    cd.shift_x = shift_x
    if ortho:
        cd.type = "ORTHO"
        cd.ortho_scale = ortho
    ob = bpy.data.objects.new(name, cd)
    c.objects.link(ob)
    ob.location = Vector(loc)
    ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return ob


def render(cam, path, res=None):
    scene = bpy.context.scene
    if res:
        scene.render.resolution_x, scene.render.resolution_y = res
    scene.camera = cam
    scene.render.filepath = path
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.ops.render.render(write_still=True)
    print("WROTE", path)


def fix_glass():
    for mat in bpy.data.materials:
        low = mat.name.lower()
        if "glass" not in low or not mat.use_nodes:
            continue
        b = next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if not b:
            continue
        frost = "frost" in low
        b.inputs["Transmission Weight"].default_value = 1.0 if not frost else 0.92
        b.inputs["Alpha"].default_value = 1.0
        b.inputs["Roughness"].default_value = 0.02 if not frost else 0.45
        b.inputs["IOR"].default_value = 1.45
        if "Thin Wall" in b.inputs:
            b.inputs["Thin Wall"].default_value = True
        if "rail" in low:
            b.inputs["Transmission Weight"].default_value = 0.85
            b.inputs["Roughness"].default_value = 0.03
            b.inputs["Base Color"].default_value = (0.55, 0.72, 0.75, 1.0)
        print("glass", mat.name, frost)
