"""Site context, street, distant vegetation, bed replanting and small fixes.

Run inside Blender after landscape.build_site():
    exec(open(r".../tools/render/context.py").read())
    build_context()
"""
import bpy
import math
import random
from mathutils import Vector

ROOT = r"C:/Users/13750/Desktop/计图大作业二-好房子"
SITE = bpy.data.collections.get("SITE")


def _col(name):
    c = bpy.data.collections.get(name)
    if not c:
        c = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(c)
    return c


def _mat(name):
    return bpy.data.materials.get(name)


def _box(name, x0, x1, y0, y1, z0, z1, mat, coll=None):
    verts = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
             (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    faces = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    ob = bpy.data.objects.new(name, me)
    (coll or SITE).objects.link(ob)
    if mat:
        ob.data.materials.append(mat)
    return ob


def _plane(name, x0, x1, y0, y1, z, mat, coll=None):
    verts = [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], [(0, 1, 2, 3)])
    me.update()
    ob = bpy.data.objects.new(name, me)
    (coll or SITE).objects.link(ob)
    if mat:
        ob.data.materials.append(mat)
    return ob


def _flat(name, color, rough=0.8, metallic=0.0, bump=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    b.inputs["Base Color"].default_value = (*color, 1.0)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metallic
    nt.links.new(b.outputs["BSDF"], out.inputs["Surface"])
    if bump:
        n = nt.nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = 120
        n.inputs["Detail"].default_value = 6
        bm = nt.nodes.new("ShaderNodeBump")
        bm.inputs["Strength"].default_value = bump
        bm.inputs["Distance"].default_value = 0.01
        nt.links.new(n.outputs["Fac"], bm.inputs["Height"])
        nt.links.new(bm.outputs["Normal"], b.inputs["Normal"])
    return m


def _lawn_far():
    src = _mat("PBR_LAWN")
    if not src:
        return src
    m = bpy.data.materials.get("PBR_LAWN_FAR")
    if not m:
        m = src.copy()
        m.name = "PBR_LAWN_FAR"
    nt = m.node_tree
    mp = next((n for n in nt.nodes if n.type == "MAPPING"), None)
    if mp:
        mp.inputs["Scale"].default_value = (1 / 7.0, 1 / 7.0, 1 / 7.0)
    return m


def clear_context():
    c = bpy.data.collections.get("CONTEXT")
    if c:
        for o in list(c.objects):
            bpy.data.objects.remove(o, do_unlink=True)
    c = _col("CONTEXT")
    for o in list(c.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    return c


def build_street():
    c = _col("CONTEXT")
    asphalt = _flat("CTX_ASPHALT", (0.045, 0.047, 0.05), rough=0.92, bump=0.25)
    kerb = _flat("CTX_KERB", (0.58, 0.57, 0.54), rough=0.8, bump=0.1)
    walk = _flat("CTX_WALK", (0.64, 0.63, 0.60), rough=0.85, bump=0.15)
    # road
    _plane("CTX_ROAD", -70, 70, -24.0, -17.3, -0.03, asphalt, c)
    # kerb + sidewalk
    _box("CTX_KERB", -70, 70, -17.35, -17.05, -0.06, 0.14, kerb, c)
    _box("CTX_WALK", -70, 70, -17.05, -15.0, -0.06, 0.10, walk, c)
    # road markings
    white = _flat("CTX_PAINT", (0.82, 0.82, 0.80), rough=0.7)
    for x in range(-64, 70, 8):
        _plane("CTX_MARK_%d" % x, x, x + 3.0, -20.9, -20.75, -0.025, white, c)
    # grass verge between walk and hedge
    lawn = _mat("PBR_LAWN")
    _plane("CTX_VERGE", -70, 70, -15.0, -13.1, -0.02, lawn, c)
    # low garden wall behind hedge line, with a gate opening at the path
    wallmat = _mat("stone") or walk
    for tag, x0, x1 in (("L", -14.0, -1.6), ("R", 1.6, 14.0)):
        _box("CTX_GARDENWALL_" + tag, x0, x1, -13.9, -13.55, -0.5, 0.55, wallmat, c)
        _box("CTX_GARDENWALL_CAP_" + tag, x0, x1, -13.98, -13.47, 0.55, 0.63, _mat("stoneCap") or wallmat, c)
    # gate piers
    for x in (-1.6, 1.4):
        _box("CTX_PIER_%s" % ("L" if x < 0 else "R"), x, x + 0.42, -14.02, -13.5, -0.5, 1.45, wallmat, c)
        _box("CTX_PIERCAP_%s" % ("L" if x < 0 else "R"), x - 0.03, x + 0.45, -14.05, -13.47, 1.45, 1.55, _mat("stoneCap") or wallmat, c)
    # house number plate on left pier
    _box("CTX_NUMBER", -1.62, -1.58, -13.62, -13.55, 0.95, 1.12, _flat("CTX_NUM", (0.9, 0.9, 0.88), 0.5), c)


def build_far_ground():
    c = _col("CONTEXT")
    m = _lawn_far()
    _plane("CTX_FARGROUND", -140, 140, -140, 140, -0.55, m, c)


def _decimated_tree():
    src = bpy.data.objects.get("TREE_00")
    if not src:
        return None
    base = bpy.data.objects.get("CTX_TREE_BASE")
    if base:
        return base
    base = src.copy()
    base.data = src.data.copy()
    base.name = "CTX_TREE_BASE"
    base.data.name = "CTX_TREE_BASE"
    _col("CONTEXT").objects.link(base)
    base.hide_render = True
    base.hide_viewport = True
    bpy.context.view_layer.objects.active = base
    md = base.modifiers.new("dec", "DECIMATE")
    md.ratio = 0.18
    bpy.ops.object.modifier_apply(modifier=md.name)
    return base


def build_distant_trees():
    c = _col("CONTEXT")
    base = _decimated_tree()
    if not base:
        return
    random.seed(12)
    spots = [(-34, -30, 2.4), (-22, -31, 2.0), (-10, -33, 2.6), (3, -30, 2.1),
             (15, -32, 2.5), (28, -29, 2.0), (38, -31, 2.3),
             (-33, 6, 2.2), (-30, 20, 2.5), (-16, 26, 2.3), (18, 27, 2.4),
             (32, 18, 2.1), (36, 4, 2.3), (-42, -8, 2.6), (44, -12, 2.4)]
    for i, (x, y, s) in enumerate(spots):
        o = base.copy()
        o.data = base.data
        o.name = "CTX_TREE_%02d" % i
        c.objects.link(o)
        o.hide_render = False
        o.hide_viewport = False
        o.location = (x + random.uniform(-1.5, 1.5), y + random.uniform(-1.5, 1.5), -0.5)
        o.rotation_euler = (0, 0, random.uniform(0, 6.28))
        o.scale = (s * random.uniform(0.9, 1.1),) * 3


def densify_hedges():
    c = _col("CONTEXT")
    shrub = None
    for n in ("shrub_02_a_LOD1", "shrub_02_b_LOD1", "shrub_02_c_LOD1", "shrub_02_d_LOD1"):
        if bpy.data.collections.get(n):
            shrub = bpy.data.collections[n].all_objects[0]
            break
    if not shrub:
        return
    # scale existing hedge pieces to a continuous 1.45 m band
    for o in bpy.data.objects:
        if o.name.startswith("HEDGE_") and o.type == "MESH":
            o.scale = (o.scale.x * 1.28, o.scale.y * 1.9, o.scale.z * 1.45)
    # fill the gap between pieces on the street side
    for i in range(-13, 13):
        if -2.2 < i < 2.2:
            continue
        x = i * 0.9
        o = shrub.copy()
        o.data = shrub.data
        o.name = "CTX_HEDGE_%02d" % (i + 20)
        c.objects.link(o)
        o.location = (x, -13.45, -0.5)
        o.scale = (0.55, 0.75, 0.62)
        o.rotation_euler = (0, 0, random.uniform(0, 6.28))


def replant_beds():
    # remove the sparse twiggy filler, keep the bed geometry
    for o in list(bpy.data.objects):
        if o.type == "MESH" and (o.name.startswith("SHRUB_") or o.name.startswith("FERN_") or o.name.startswith("PLANT_")):
            bpy.data.objects.remove(o, do_unlink=True)
    c = _col("CONTEXT")
    variants = []
    for n in ("shrub_02_a_LOD1", "shrub_02_b_LOD1", "shrub_02_c_LOD1", "shrub_02_d_LOD1"):
        col = bpy.data.collections.get(n)
        if col:
            variants.append(col.all_objects[0])
    ferns = []
    fc = bpy.data.collections.get("fern_02")
    if fc:
        ferns = [o for o in fc.all_objects][:4]
    if not variants:
        return
    random.seed(7)
    beds = [(-5.6, -3.0, -11.1, -8.5), (2.6, 5.6, -11.1, -8.5)]
    for bi, (x0, x1, y0, y1) in enumerate(beds):
        for i in range(14):
            o = variants[i % len(variants)].copy()
            o.data = variants[i % len(variants)].data
            o.name = "CTX_BEDSHRUB_%d_%02d" % (bi, i)
            c.objects.link(o)
            o.location = (random.uniform(x0, x1), random.uniform(y0, y1), -0.5)
            s = random.uniform(0.45, 0.85)
            o.scale = (s, s, s * random.uniform(0.8, 1.15))
            o.rotation_euler = (0, 0, random.uniform(0, 6.28))
        for i in range(5):
            o = variants[(i + 2) % len(variants)].copy()
            o.data = variants[(i + 2) % len(variants)].data
            o.name = "CTX_BEDFERN_%d_%02d" % (bi, i)
            c.objects.link(o)
            o.location = (random.uniform(x0, x1), random.uniform(y0, y1), -0.5)
            s = random.uniform(0.5, 0.75)
            o.scale = (s, s, s)
            o.rotation_euler = (0, 0, random.uniform(0, 6.28))


def tune_lawn():
    m = _mat("PBR_LAWN")
    if not m:
        return
    nt = m.node_tree
    bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if not bsdf or not bsdf.inputs["Base Color"].is_linked:
        return
    src = bsdf.inputs["Base Color"].links[0].from_socket
    hs = nt.nodes.new("ShaderNodeHueSaturation")
    hs.inputs["Saturation"].default_value = 0.78
    hs.inputs["Value"].default_value = 0.82
    hs.location = (100, 300)
    nt.links.new(src, hs.inputs["Color"])
    nt.links.new(hs.outputs["Color"], bsdf.inputs["Base Color"])
    mp = next((n for n in nt.nodes if n.type == "MAPPING"), None)
    if mp:
        mp.inputs["Scale"].default_value = (1 / 3.2, 1 / 3.2, 1 / 3.2)


def lamp_lights(watt=22.0):
    """Give the exported lamp placeholders a warm glow for night/exterior shots."""
    n = 0
    for o in bpy.data.objects:
        if o.type == "LIGHT" and o.data.type == "POINT" and o.data.energy == 0:
            o.data.energy = watt
            o.data.color = (1.0, 0.78, 0.55)
            o.data.shadow_soft_size = 0.08
            n += 1
    print("lamps lit", n)


def build_context():
    clear_context()
    build_far_ground()
    build_street()
    densify_hedges()
    replant_beds()
    build_distant_trees()
    tune_lawn()
    print("CONTEXT objects", len(_col("CONTEXT").objects))


if __name__ == "__main__":
    build_context()
