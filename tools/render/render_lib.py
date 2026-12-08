"""Shared render configuration for the house visualisation.

Loaded by setup_scene.py (interactive Blender) and render_batch.py (background).
All paths are absolute so background renders do not depend on the CWD.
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

ENVS = {
    "day": {
        "hdri": HDRI["day"],
        "strength": 1.25,
        "rot_z": 0.0,
        "exposure": 0.45,
        "sun": {"dir": (16.0, 20.0, -18.0), "energy": 4.0, "angle": 1.2,
                "color": (1.0, 0.95, 0.88)},
        "fill": {"dir": (-18.0, -16.0, -20.0), "energy": 1.1, "angle": 25.0,
                 "color": (0.82, 0.90, 1.0)},
    },
    "cloudy": {
        "hdri": HDRI["cloudy"],
        "strength": 1.5,
        "rot_z": 0.0,
        "exposure": 0.35,
        "sun": {"dir": (10.0, 16.0, -24.0), "energy": 0.8, "angle": 35.0,
                "color": (0.90, 0.95, 1.0)},
        "fill": {"dir": (-14.0, -10.0, -20.0), "energy": 0.45, "angle": 45.0,
                 "color": (0.90, 0.95, 1.0)},
    },
    "sunset": {
        "hdri": HDRI["sunset"],
        "strength": 1.1,
        "rot_z": 0.0,
        "exposure": 0.0,
        "sun": {"dir": (24.0, 10.0, -4.5), "energy": 2.6, "angle": 1.0,
                "color": (1.0, 0.55, 0.28)},
        "fill": {"dir": (-12.0, -14.0, -10.0), "energy": 0.22, "angle": 45.0,
                 "color": (0.55, 0.65, 1.0)},
    },
}

# area = multiplier on the base ceiling-light power, color = light tint,
# bulbs = lamp-bulb emission strength, ext = switch the exterior accent lights on
LIGHT_PROFILES = {
    "day_ext":    {"area": 0.18, "area_color": (1.0, 0.97, 0.93), "bulbs": 0.0, "ext": False},
    "day_int":    {"area": 1.00, "area_color": (1.0, 0.95, 0.89), "bulbs": 0.35, "ext": False},
    "cloudy_ext": {"area": 0.30, "area_color": (0.95, 0.97, 1.0), "bulbs": 0.2, "ext": False},
    "sunset_ext": {"area": 1.00, "area_color": (1.0, 0.62, 0.35), "bulbs": 4.0, "ext": True},
    "sunset_int": {"area": 1.00, "area_color": (1.0, 0.62, 0.35), "bulbs": 4.0, "ext": True},
}

EXT_ACCENT_NAMES = ("EXT_WASH_L", "EXT_WASH_R", "EXT_PATH_01", "EXT_PATH_02",
                    "EXT_PATH_03", "EXT_PATH_04", "EXT_T_SCONCE")

INTERIOR_BASE_ENERGY = {
    "L_living": 220.0, "L_dining": 180.0, "L_kitchen": 170.0,
    "L_bed1": 170.0, "L_bed2": 150.0, "L_bath1": 90.0, "L_bath2": 90.0,
    "L_study": 160.0, "L_master": 170.0, "L_corr": 80.0, "L_entry": 60.0,
}
INTERIOR_LIGHT_BASE = {k: (v, (1.0, 0.95, 0.88)) for k, v in INTERIOR_BASE_ENERGY.items()}


def _set(obj, attr, value):
    try:
        setattr(obj, attr, value)
    except Exception as exc:
        print("  ! could not set", obj, attr, value, exc)


def ensure_collections(scene):
    rs = bpy.data.collections.get("RENDER_SCENE")
    if not rs:
        rs = bpy.data.collections.new("RENDER_SCENE")
        scene.collection.children.link(rs)
    if rs.name not in [c.name for c in scene.collection.children]:
        scene.collection.children.link(rs)
    out = {}
    for name in ("RENDER_CAMERAS", "RENDER_LIGHTS", "RENDER_ENVIRONMENT",
                 "RENDER_BACKDROP", "RENDER_HELPERS"):
        col = bpy.data.collections.get(name)
        if not col:
            col = bpy.data.collections.new(name)
        if col.name not in [c.name for c in rs.children]:
            rs.children.link(col)
        out[name] = col
    return rs, out


def setup_world(scene):
    w = bpy.data.worlds.get("W_RENDER")
    if not w:
        w = bpy.data.worlds.new("W_RENDER")
    scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.name = "WORLD_BG"
    env = nt.nodes.new("ShaderNodeTexEnvironment")
    env.name = "WORLD_HDRI"
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.name = "WORLD_MAP"
    tc = nt.nodes.new("ShaderNodeTexCoord")
    out.location = (600, 0)
    bg.location = (400, 0)
    env.location = (200, 0)
    mp.location = (0, 0)
    tc.location = (-200, 0)
    nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], env.inputs["Vector"])
    nt.links.new(env.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    return w


def apply_environment(scene, env_name):
    cfg = ENVS[env_name]
    w = scene.world if scene.world and scene.world.name == "W_RENDER" else setup_world(scene)
    nt = w.node_tree
    env_node = nt.nodes["WORLD_HDRI"]
    img = bpy.data.images.load(cfg["hdri"], check_existing=True)
    try:
        img.colorspace_settings.name = "Linear Rec.709"
    except Exception:
        pass
    env_node.image = img
    nt.nodes["WORLD_MAP"].inputs["Rotation"].default_value = (0.0, 0.0, cfg["rot_z"])
    nt.nodes["WORLD_BG"].inputs["Strength"].default_value = cfg["strength"]

    sun = bpy.data.objects.get("SUN_KEY")
    fill = bpy.data.objects.get("SUN_FILL")
    for obj, key in ((sun, "sun"), (fill, "fill")):
        if not obj:
            continue
        c = cfg[key]
        d = Vector(c["dir"]).normalized()
        obj.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
        obj.data.energy = c["energy"]
        obj.data.angle = math.radians(c["angle"])
        obj.data.color = c["color"]
    scene.view_settings.exposure = cfg["exposure"]
    scene["render_env"] = env_name
    return cfg


def apply_lights(scene, profile_name):
    p = LIGHT_PROFILES[profile_name]
    for name, (energy, color) in INTERIOR_LIGHT_BASE.items():
        obj = bpy.data.objects.get(name)
        if not obj:
            continue
        obj.data.energy = energy * p["area"]
        obj.data.color = p["area_color"]
    for name in EXT_ACCENT_NAMES:
        obj = bpy.data.objects.get(name)
        if obj:
            obj.hide_render = not p["ext"]
    for mat in bpy.data.materials:
        if mat.name.startswith("lamp_bulb") and mat.use_nodes:
            for n in mat.node_tree.nodes:
                if n.type == "BSDF_PRINCIPLED":
                    n.inputs["Emission Strength"].default_value = p["bulbs"]
                    n.inputs["Emission Color"].default_value = (1.0, 0.72, 0.42, 1.0)
    scene["render_lights"] = profile_name


def fix_glass_materials():
    changed = []
    for mat in bpy.data.materials:
        low = mat.name.lower()
        if "glass" not in low or not mat.use_nodes:
            continue
        bsdf = next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if not bsdf:
            continue
        frost = "frost" in low
        bsdf.inputs["Transmission Weight"].default_value = 0.9 if frost else 1.0
        bsdf.inputs["Alpha"].default_value = 1.0
        bsdf.inputs["Roughness"].default_value = 0.5 if frost else 0.03
        bsdf.inputs["IOR"].default_value = 1.45
        bsdf.inputs["Coat Weight"].default_value = 0.0
        if "Thin Wall" in bsdf.inputs:
            bsdf.inputs["Thin Wall"].default_value = True
        if "Metallic" in bsdf.inputs and "rail" in low:
            bsdf.inputs["Metallic"].default_value = 0.0
        mat.blend_method = "BLEND"
        changed.append(mat.name)
    print("GLASS FIXED:", len(changed))
    return changed


def _principled(mat):
    return next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)


def refine_materials():
    """Small PBR corrections that survive the glTF import limitations."""
    # frosted shower glass: neutral tint instead of green
    for mat in bpy.data.materials:
        if "glass" not in mat.name.lower() or not mat.use_nodes:
            continue
        if "frost" in mat.name.lower():
            b = _principled(mat)
            if b:
                b.inputs["Base Color"].default_value = (0.86, 0.89, 0.89, 1.0)
                b.inputs["Roughness"].default_value = 0.42
                b.inputs["Transmission Weight"].default_value = 0.9
    # mirrors
    for mat in bpy.data.materials:
        if mat.name.lower().startswith("mirror") and mat.use_nodes:
            b = _principled(mat)
            if b:
                b.inputs["Base Color"].default_value = (0.95, 0.95, 0.95, 1.0)
                b.inputs["Metallic"].default_value = 1.0
                b.inputs["Roughness"].default_value = 0.02

    # grass: break the flat colour with soft patches + micro relief
    for gname in ("MAT_GROUND_GRASS", "GRASS_F"):
        mat = bpy.data.materials.get(gname)
        if not mat or not mat.use_nodes:
            continue
        nt = mat.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (600, 0)
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location = (300, 0)
        bsdf.inputs["Roughness"].default_value = 0.96
        bsdf.inputs["Specular IOR Level"].default_value = 0.2
        tc = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-800, 0)
        n1 = nt.nodes.new("ShaderNodeTexNoise"); n1.location = (-550, 120)
        n1.inputs["Scale"].default_value = 0.7
        n1.inputs["Detail"].default_value = 6.0
        n1.inputs["Roughness"].default_value = 0.65
        ramp = nt.nodes.new("ShaderNodeValToRGB"); ramp.location = (-300, 120)
        ramp.color_ramp.elements[0].position = 0.30
        ramp.color_ramp.elements[0].color = (0.115, 0.145, 0.060, 1.0)
        ramp.color_ramp.elements[1].position = 0.72
        ramp.color_ramp.elements[1].color = (0.215, 0.265, 0.115, 1.0)
        n2 = nt.nodes.new("ShaderNodeTexNoise"); n2.location = (-550, -220)
        n2.inputs["Scale"].default_value = 9.0
        n2.inputs["Detail"].default_value = 4.0
        bump = nt.nodes.new("ShaderNodeBump"); bump.location = (-300, -220)
        bump.inputs["Strength"].default_value = 0.28
        bump.inputs["Distance"].default_value = 0.04
        nt.links.new(tc.outputs["Object"], n1.inputs["Vector"])
        nt.links.new(tc.outputs["Object"], n2.inputs["Vector"])
        nt.links.new(n1.outputs["Fac"], ramp.inputs["Fac"])
        nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
        nt.links.new(n2.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    # foliage / stucco micro-relief
    for mat in bpy.data.materials:
        low = mat.name.lower()
        if not mat.use_nodes:
            continue
        if not (low.startswith("leaf") or low.startswith("plant") or low.startswith("mat_plant") or low.startswith("mat_wall_ivory")):
            continue
        b = _principled(mat)
        if not b or b.inputs["Normal"].is_linked:
            continue
        nt = mat.node_tree
        tc = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-700, -500)
        noise = nt.nodes.new("ShaderNodeTexNoise"); noise.location = (-500, -500)
        if low.startswith("mat_wall_ivory"):
            noise.inputs["Scale"].default_value = 38.0
            strength, dist = 0.10, 0.006
            b.inputs["Roughness"].default_value = 0.82
        else:
            noise.inputs["Scale"].default_value = 26.0
            strength, dist = 0.18, 0.01
        noise.inputs["Detail"].default_value = 5.0
        bump = nt.nodes.new("ShaderNodeBump"); bump.location = (-260, -500)
        bump.inputs["Strength"].default_value = strength
        bump.inputs["Distance"].default_value = dist
        nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
        nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    print("MATERIALS REFINED")


def setup_compositor(scene):
    scene.use_nodes = True
    scene.render.use_compositing = True
    ng = bpy.data.node_groups.get("RENDER_COMPOSITOR")
    if not ng:
        ng = bpy.data.node_groups.new("RENDER_COMPOSITOR", "CompositorNodeTree")
        ng.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    scene.compositing_node_group = ng
    nt = ng
    nt.nodes.clear()
    rl = nt.nodes.new("CompositorNodeRLayers")
    rl.location = (-400, 0)
    glare = nt.nodes.new("CompositorNodeGlare")
    glare.inputs["Type"].default_value = "Fog Glow"
    glare.inputs["Quality"].default_value = "High"
    glare.inputs["Threshold"].default_value = 1.2
    glare.inputs["Size"].default_value = 0.6
    glare.inputs["Strength"].default_value = 0.12
    glare.location = (-160, 0)
    bc = nt.nodes.new("CompositorNodeBrightContrast")
    bc.inputs["Brightness"].default_value = 0.0
    bc.inputs["Contrast"].default_value = 4.0
    bc.location = (80, 0)
    comp = nt.nodes.new("NodeGroupOutput")
    comp.location = (320, 0)
    nt.links.new(rl.outputs["Image"], glare.inputs["Image"])
    nt.links.new(glare.outputs["Image"], bc.inputs["Image"])
    nt.links.new(bc.outputs["Image"], comp.inputs[0])


def setup_cycles(scene):
    scene.render.engine = "CYCLES"
    scene.cycles.device = "GPU"
    scene.cycles.samples = 128
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.02
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = "OPENIMAGEDENOISE"
    _set(scene.cycles, "denoising_input_passes", "RGB_ALBEDO_NORMAL")
    _set(scene.cycles, "denoising_prefilter", "ACCURATE")
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 4
    scene.cycles.glossy_bounces = 4
    scene.cycles.transmission_bounces = 8
    _set(scene.cycles, "transparent_max_bounces", 8)
    scene.cycles.volume_bounces = 0
    scene.cycles.caustics_reflective = False
    scene.cycles.caustics_refractive = False
    _set(scene.cycles, "use_light_tree", True)
    scene.cycles.use_adaptive_sampling = True
    scene.render.film_transparent = False

    vs = scene.view_settings
    vs.view_transform = "AgX"
    vs.look = "None"
    vs.gamma = 1.0
    vs.exposure = 0.0
    scene.display_settings.display_device = "sRGB"

    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.image_settings.color_depth = "8"
    scene.render.image_settings.compression = 15
    scene.render.use_file_extension = True


def setup_gpu():
    prefs = bpy.context.preferences.addons["cycles"].preferences
    try:
        prefs.compute_device_type = "OPTIX"
    except Exception:
        prefs.compute_device_type = "CUDA"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = d.type in ("OPTIX", "CUDA") and "NVIDIA" in d.name
    bpy.context.scene.cycles.device = "GPU"
    return [(d.name, d.type, d.use) for d in prefs.devices]


PREVIEW = dict(res=(1280, 720), samples=24, threshold=0.06)
FINAL = dict(res=(1920, 1080), samples=128, threshold=0.02)


def apply_quality(scene, quality):
    q = PREVIEW if quality == "preview" else FINAL
    scene.render.resolution_x, scene.render.resolution_y = q["res"]
    scene.cycles.samples = q["samples"]
    scene.cycles.adaptive_threshold = q["threshold"]


def setup_scene_extras(scene, cols):
    """Backdrop plane, sun lamps, extra lights, helpers. Idempotent."""
    # --- distant ground so the 80x80 site has a horizon ---
    if "BACKDROP_GROUND" not in bpy.data.objects:
        mat = bpy.data.materials.get("RB_DISTANT_GROUND")
        if not mat:
            mat = bpy.data.materials.new("RB_DISTANT_GROUND")
            mat.use_nodes = True
            b = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
            b.inputs["Base Color"].default_value = (0.075, 0.10, 0.048, 1.0)
            b.inputs["Roughness"].default_value = 1.0
            b.inputs["Specular IOR Level"].default_value = 0.15
        me = bpy.data.meshes.new("BACKDROP_GROUND")
        verts = [(-600, -600, 0), (600, -600, 0), (600, 600, 0), (-600, 600, 0)]
        me.from_pydata(verts, [], [(0, 1, 2, 3)])
        ob = bpy.data.objects.new("BACKDROP_GROUND", me)
        ob.location = (0, 0, -0.06)
        ob.data.materials.append(mat)
        cols["RENDER_BACKDROP"].objects.link(ob)

    # --- suns ---
    def sun(name, energy, angle_deg, color):
        if name in bpy.data.objects:
            return bpy.data.objects[name]
        L = bpy.data.lights.new(name, "SUN")
        L.energy = energy
        L.angle = math.radians(angle_deg)
        L.color = color
        ob = bpy.data.objects.new(name, L)
        ob.location = (0, 0, 30)
        cols["RENDER_LIGHTS"].objects.link(ob)
        return ob
    sun("SUN_KEY", 4.0, 1.2, (1.0, 0.95, 0.88))
    sun("SUN_FILL", 0.55, 25.0, (0.82, 0.90, 1.0))

    # --- move the existing ceiling lights into RENDER_LIGHTS and remember bases ---
    for name in ("L_living", "L_dining", "L_kitchen", "L_bed1", "L_bed2",
                 "L_bath1", "L_bath2", "L_study", "L_master", "L_corr"):
        ob = bpy.data.objects.get(name)
        if not ob:
            continue
        INTERIOR_LIGHT_BASE[name] = (INTERIOR_BASE_ENERGY[name], tuple(ob.data.color))
        if cols["RENDER_LIGHTS"].name not in [c.name for c in ob.users_collection]:
            for c in list(ob.users_collection):
                c.objects.unlink(ob)
            cols["RENDER_LIGHTS"].objects.link(ob)

    # --- extra interior / exterior fixtures ---
    def area(name, loc, size, energy, color=(1.0, 0.95, 0.88), shape="SQUARE"):
        if name in bpy.data.objects:
            ob = bpy.data.objects[name]
            return ob
        L = bpy.data.lights.new(name, "AREA")
        L.shape = shape
        L.size = size
        L.energy = energy
        L.color = color
        ob = bpy.data.objects.new(name, L)
        ob.location = loc
        cols["RENDER_LIGHTS"].objects.link(ob)
        return ob

    entry = area("L_entry", (0.0, -3.55, 3.30), 0.9, 60.0)
    entry.rotation_euler = (0, 0, 0)
    INTERIOR_LIGHT_BASE["L_entry"] = (INTERIOR_BASE_ENERGY["L_entry"], (1.0, 0.95, 0.88))

    # exterior accent lights (sunset only)
    for nm, x in (("EXT_WASH_L", -1.65), ("EXT_WASH_R", 1.65)):
        if nm not in bpy.data.objects:
            L = bpy.data.lights.new(nm, "AREA")
            L.shape = "RECTANGLE"
            L.size = 0.9
            L.size_y = 0.18
            L.energy = 22.0
            L.color = (1.0, 0.62, 0.32)
            ob = bpy.data.objects.new(nm, L)
            ob.location = (x, -4.86, 0.28)
            ob.rotation_euler = (math.radians(90), 0, 0)
            ob.visible_camera = False
            cols["RENDER_LIGHTS"].objects.link(ob)
        bpy.data.objects[nm].hide_render = True

    path_spots = [(-3.9, -7.6), (2.9, -8.4), (-6.4, -1.0), (7.6, -1.8)]
    for i, (x, y) in enumerate(path_spots, 1):
        nm = "EXT_PATH_%02d" % i
        if nm not in bpy.data.objects:
            L = bpy.data.lights.new(nm, "POINT")
            L.energy = 7.0
            L.color = (1.0, 0.58, 0.28)
            L.shadow_soft_size = 0.06
            ob = bpy.data.objects.new(nm, L)
            ob.location = (x, y, 0.45)
            cols["RENDER_LIGHTS"].objects.link(ob)
        bpy.data.objects[nm].hide_render = True

    if "EXT_T_SCONCE" not in bpy.data.objects:
        L = bpy.data.lights.new("EXT_T_SCONCE", "POINT")
        L.energy = 18.0
        L.color = (1.0, 0.6, 0.3)
        L.shadow_soft_size = 0.08
        ob = bpy.data.objects.new("EXT_T_SCONCE", L)
        ob.location = (5.75, -2.9, 6.45)
        cols["RENDER_LIGHTS"].objects.link(ob)
    bpy.data.objects["EXT_T_SCONCE"].hide_render = True

    return cols


def make_camera(cols, name, pos, target, lens, level=True, shift_y=0.0, clip=0.08):
    old = bpy.data.objects.get(name)
    if old:
        bpy.data.objects.remove(old, do_unlink=True)
    cam_data = bpy.data.cameras.new(name)
    cam_data.lens = lens
    cam_data.sensor_width = 36
    cam_data.clip_start = clip
    cam_data.clip_end = 3000
    cam_data.shift_y = shift_y
    cam = bpy.data.objects.new(name, cam_data)
    cols["RENDER_CAMERAS"].objects.link(cam)
    cam.location = pos
    d = Vector(target) - Vector(pos)
    if level:
        d.z = 0.0
        yaw = math.atan2(-d.x, d.y)
        cam.rotation_euler = (math.pi / 2.0, 0.0, yaw)
    else:
        cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()

    tgt = bpy.data.objects.get("TGT_" + name)
    if not tgt:
        tgt = bpy.data.objects.new("TGT_" + name, None)
        tgt.empty_display_size = 0.2
        cols["RENDER_HELPERS"].objects.link(tgt)
    tgt.location = target
    cam["target"] = list(target)
    return cam


CAMERAS = [
    # name, position, target, lens, level
    ("EXT_FRONT",    (0.0, -28.0, 4.0),   (0.0, 0.0, 4.0),    45, True),
    ("EXT_LEFT45",   (-19.0, -19.0, 4.2), (0.0, 0.0, 4.2),    38, True),
    ("EXT_RIGHT45",  (19.0, -19.0, 4.2),  (0.0, 0.0, 4.2),    38, True),
    ("EXT_BACK",     (0.0, 28.0, 3.9),    (0.0, 0.0, 3.9),    55, True),
    ("EXT_SIDE",     (30.0, 1.0, 3.6),    (0.0, 1.0, 3.6),    45, True),
    ("EXT_ENTRY",    (3.0, -12.4, 2.05),  (0.6, -4.55, 1.95), 35, True),
    ("EXT_COURTYARD", (0.5, -22.0, 1.9), (-0.4, -4.0, 2.2),  24, True),
    ("EXT_AERIAL",   (13.0, -17.0, 17.5), (0.5, 0.5, 2.0),    40, False),

    ("INT_LIVING",   (-5.3, 1.2, 1.62),   (-2.8, -3.6, 1.1),  20, False),
    ("INT_DINING",   (-2.05, 0.95, 1.55), (-4.9, 2.9, 1.05),  22, False),
    ("INT_KITCHEN",  (2.85, 2.05, 1.55),  (5.4, 4.1, 0.95),   17, False),
    ("INT_BED1",     (3.45, -1.30, 1.55), (5.15, -3.85, 1.02), 18, False),
    ("INT_BATH1",    (2.75, 1.30, 1.60),  (5.0, -0.30, 1.0),  15, False),
    ("INT_STUDY",    (-5.35, 0.15, 5.15), (-3.35, 3.55, 4.45), 18, False),
    ("INT_MASTER",   (2.75, -0.85, 5.15), (5.4, -2.0, 4.4),   17, False),
    ("INT_TERRACE",  (5.55, -3.05, 5.35), (2.1, -3.95, 4.5),  18, False),
]
