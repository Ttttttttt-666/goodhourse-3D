"""PBR material library for the archviz scene.

Uses Poly Haven CC0 1k textures downloaded into assets/textures.
Render materials use world-space box projection so tiling is continuous
across separate wall/floor objects (no visible UV seams).

The original GLB materials are preserved as "<name>_WEB" copies so the
web/GLB export can be restored later.
"""
import bpy
import os

ROOT = r"C:\Users\13750\Desktop\计图大作业二-好房子"
TEX = os.path.join(ROOT, "assets", "textures")
_imgs = {}


def img(slug, role, noncolor=False):
    key = (slug, role)
    if key in _imgs:
        return _imgs[key]
    path = os.path.join(TEX, f"{slug}_{role}.jpg")
    im = bpy.data.images.load(path, check_existing=True)
    im.colorspace_settings.name = "Non-Color" if noncolor else "sRGB"
    _imgs[key] = im
    return im


def _principled(mat):
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (600, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (300, 0)
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return nt, bsdf, out


def apply_pbr(mat, slug, size, tint=(1, 1, 1), rough=1.0, normal=1.0,
              metallic=0.0, spec=0.5, sheen=0.0, roughness_floor=0.0,
              coat=0.0, emission=None):
    """Build a PBR node tree on `mat` from a Poly Haven texture set."""
    nt, bsdf, out = _principled(mat)
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    geo.location = (-900, 0)
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.location = (-700, 0)
    mp.inputs["Scale"].default_value = (1.0 / size, 1.0 / size, 1.0 / size)
    nt.links.new(geo.outputs["Position"], mp.inputs["Vector"])

    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img(slug, "diff")
    tex.projection = "BOX"
    tex.projection_blend = 0.15
    tex.interpolation = "Cubic"
    tex.location = (-450, 220)
    nt.links.new(mp.outputs["Vector"], tex.inputs["Vector"])

    if tuple(tint) == (1, 1, 1):
        col_out = tex.outputs["Color"]
    else:
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.blend_type = "MULTIPLY"
        mix.inputs["Factor"].default_value = 1.0
        mix.location = (-150, 220)
        nt.links.new(tex.outputs["Color"], mix.inputs[6])
        mix.inputs[7].default_value = (*tint, 1.0)
        col_out = mix.outputs[2]
    nt.links.new(col_out, bsdf.inputs["Base Color"])

    rtex = nt.nodes.new("ShaderNodeTexImage")
    rtex.image = img(slug, "rough", noncolor=True)
    rtex.projection = "BOX"
    rtex.projection_blend = 0.15
    rtex.location = (-450, -20)
    nt.links.new(mp.outputs["Vector"], rtex.inputs["Vector"])
    if rough != 1.0 or roughness_floor:
        mr = nt.nodes.new("ShaderNodeMath")
        mr.operation = "MULTIPLY_ADD"
        mr.inputs[1].default_value = rough
        mr.inputs[2].default_value = roughness_floor
        mr.location = (-150, -20)
        nt.links.new(rtex.outputs["Color"], mr.inputs[0])
        nt.links.new(mr.outputs[0], bsdf.inputs["Roughness"])
    else:
        nt.links.new(rtex.outputs["Color"], bsdf.inputs["Roughness"])

    if normal > 0:
        ntex = nt.nodes.new("ShaderNodeTexImage")
        ntex.image = img(slug, "nor", noncolor=True)
        ntex.projection = "BOX"
        ntex.projection_blend = 0.15
        ntex.location = (-450, -300)
        nt.links.new(mp.outputs["Vector"], ntex.inputs["Vector"])
        nmap = nt.nodes.new("ShaderNodeNormalMap")
        nmap.inputs["Strength"].default_value = normal
        nmap.location = (-150, -300)
        nt.links.new(ntex.outputs["Color"], nmap.inputs["Color"])
        nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])

    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Specular IOR Level"].default_value = spec
    if sheen:
        bsdf.inputs["Sheen Weight"].default_value = sheen
        bsdf.inputs["Sheen Roughness"].default_value = 0.45
    if coat:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = 0.12
    if emission:
        bsdf.inputs["Emission Color"].default_value = (*emission[0], 1)
        bsdf.inputs["Emission Strength"].default_value = emission[1]
    return mat


def flat_pbr(mat, color, rough=0.5, metallic=0.0, spec=0.5, coat=0.0,
             sheen=0.0, emission=None, noise_bump=0.0):
    nt, bsdf, out = _principled(mat)
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Specular IOR Level"].default_value = spec
    if coat:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = 0.08
    if sheen:
        bsdf.inputs["Sheen Weight"].default_value = sheen
    if emission:
        bsdf.inputs["Emission Color"].default_value = (*emission[0], 1)
        bsdf.inputs["Emission Strength"].default_value = emission[1]
    if noise_bump > 0:
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = 40.0
        nz.inputs["Detail"].default_value = 6.0
        nz.inputs["Roughness"].default_value = 0.6
        nz.location = (-400, -200)
        nt.links.new(geo.outputs["Position"], nz.inputs["Vector"])
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = noise_bump
        bump.inputs["Distance"].default_value = 0.02
        bump.location = (-150, -200)
        nt.links.new(nz.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


WEB_MATS = []


def save_web_copies():
    """Duplicate every material before conversion so the GLB export can use it."""
    global WEB_MATS
    WEB_MATS = []
    for m in list(bpy.data.materials):
        if m.name.endswith("_WEB") or m.name.startswith("PBR_"):
            continue
        cp = m.copy()
        cp.name = m.name + "_WEB"
        cp.use_fake_user = True
        WEB_MATS.append(cp.name)


ARCH = {
    "stucco":      dict(slug="white_stucco", size=2.0, tint=(1.0, 0.98, 0.94), rough=1.0, normal=0.55),
    "stuccoWarm":  dict(slug="white_stucco", size=2.0, tint=(0.99, 0.95, 0.88), rough=1.0, normal=0.6),
    "stone":       dict(slug="stone_tile_wall", size=2.2, tint=(1.0, 1.0, 1.0), rough=1.0, normal=1.0),
    "stoneDark":   dict(slug="stone_tile_wall", size=2.2, tint=(0.72, 0.73, 0.74), rough=1.0, normal=1.0),
    "stoneCap":    dict(slug="stone_tile_wall", size=2.2, tint=(0.9, 0.9, 0.9), rough=1.0, normal=0.6),
    "pave":        dict(slug="rectangular_paving", size=2.0, tint=(1.0, 0.99, 0.97), rough=1.0, normal=1.0),
    "paveDark":    dict(slug="rectangular_paving", size=2.0, tint=(0.62, 0.63, 0.64), rough=1.0, normal=1.0),
    "floorWood":   dict(slug="wood_floor", size=1.7, tint=(1.0, 1.0, 1.0), rough=1.0, normal=0.7, coat=0.12),
    "wood":        dict(slug="teak_veneer", size=1.0, tint=(0.72, 0.52, 0.36), rough=1.0, normal=0.6, coat=0.15),
    "woodDark":    dict(slug="teak_veneer", size=1.0, tint=(0.45, 0.33, 0.24), rough=1.0, normal=0.6),
    "woodPlain":   dict(slug="teak_veneer", size=1.2, tint=(0.62, 0.5, 0.4), rough=1.0, normal=0.7),
    "wallIn":      dict(slug="white_stucco", size=2.6, tint=(1.0, 0.99, 0.96), rough=1.0, normal=0.35),
}


def build_architecture():
    for name, kw in ARCH.items():
        m = bpy.data.materials.get(name)
        if m:
            apply_pbr(m, **kw)

    # dark metal for frames, roof edge
    for name in ("metal", "metal_black_matte", "frame_black", "roofEdge", "metalLight"):
        m = bpy.data.materials.get(name)
        if m:
            if name == "metalLight":
                flat_pbr(m, (0.55, 0.56, 0.57), rough=0.35, metallic=0.9)
            else:
                flat_pbr(m, (0.045, 0.048, 0.052), rough=0.34, metallic=0.85)
    m = bpy.data.materials.get("roof")
    if m:
        flat_pbr(m, (0.045, 0.05, 0.055), rough=0.52, metallic=0.35, noise_bump=0.05)
    m = bpy.data.materials.get("concrete")
    if m:
        flat_pbr(m, (0.62, 0.61, 0.58), rough=0.82, noise_bump=0.12)
    m = bpy.data.materials.get("soil")
    if m:
        flat_pbr(m, (0.13, 0.095, 0.07), rough=0.95, noise_bump=0.35)
