"""Landscape + site build for the imported house.

Replaces the flat/simple Three.js site with a real garden:
lawn, raised beds, hedges, Poly Haven trees/shrubs/ferns, pool, path lights.
Run after materials.py is loaded (apply_pbr available).
"""
import bpy
import math
import os

ROOT = r"C:/Users/13750/Desktop/计图大作业二-好房子"
SITE = bpy.data.collections.get("SITE") or bpy.data.collections.new("SITE")
if SITE.name not in bpy.context.scene.collection.children:
    bpy.context.scene.collection.children.link(SITE)


def link(obj, coll=SITE):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    coll.objects.link(obj)
    return obj


def mesh_box(name, loc, size, mat, rot=(0, 0, 0), bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        m = o.modifiers.new("bev", "BEVEL")
        m.width = bevel
        m.segments = 2
    if mat:
        o.data.materials.append(mat)
    link(o)
    return o


def mesh_plane(name, x0, x1, y0, y1, z, mat, subdiv=0):
    me = bpy.data.meshes.new(name)
    me.from_pydata([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [], [(0, 1, 2, 3)])
    o = bpy.data.objects.new(name, me)
    SITE.objects.link(o)
    if mat:
        o.data.materials.append(mat)
    return o


def mat(name):
    return bpy.data.materials.get(name)


def ground():
    for o in list(SITE.objects):
        if o.name.startswith("SITE_lawn"):
            bpy.data.objects.remove(o, do_unlink=True)
    lawn = mat("PBR_LAWN")
    # split the lawn around the pool so no grass shows through the water
    px0, px1, py0, py1 = -12.4, -9.3, -3.6, 0.6
    mesh_plane("SITE_lawn_left", -30, px0, -30, 30, -0.5, lawn)
    mesh_plane("SITE_lawn_right", px1, 30, -30, 30, -0.5, lawn)
    mesh_plane("SITE_lawn_front", px0, px1, -30, py0, -0.5, lawn)
    mesh_plane("SITE_lawn_back", px0, px1, py1, 30, -0.5, lawn)
    return None


def pool():
    px0, px1, py0, py1 = -12.4, -9.3, -3.6, 0.6
    # ground is already a full plane; cut the pool visually with a raised coping
    cop = mat("stoneCap") or mat("stone")
    # coping ring
    w = 0.32
    mesh_box("POOL_coping_w", ((px0 + px1) / 2, py0 - w / 2, -0.32), (px1 - px0 + 2 * w, w, 0.16), cop, bevel=0.02)
    mesh_box("POOL_coping_e", ((px0 + px1) / 2, py1 + w / 2, -0.32), (px1 - px0 + 2 * w, w, 0.16), cop, bevel=0.02)
    mesh_box("POOL_coping_n", (px0 - w / 2, (py0 + py1) / 2, -0.32), (w, py1 - py0, 0.16), cop, bevel=0.02)
    mesh_box("POOL_coping_s", (px1 + w / 2, (py0 + py1) / 2, -0.32), (w, py1 - py0, 0.16), cop, bevel=0.02)
    # shell walls
    wallm = mat("stucco") or cop
    mesh_box("POOL_wall_w", (px0 - 0.02, (py0 + py1) / 2, -0.95), (0.1, py1 - py0, 1.3), wallm)
    mesh_box("POOL_wall_e", (px1 + 0.02, (py0 + py1) / 2, -0.95), (0.1, py1 - py0, 1.3), wallm)
    mesh_box("POOL_wall_s", ((px0 + px1) / 2, py0 - 0.02, -0.95), (px1 - px0, 0.1, 1.3), wallm)
    mesh_box("POOL_wall_n", ((px0 + px1) / 2, py1 + 0.02, -0.95), (px1 - px0, 0.1, 1.3), wallm)
    # dark tiled bottom
    b = mat("POOL_bottom") or bpy.data.materials.new("POOL_bottom")
    flat_pbr(b, (0.02, 0.10, 0.12), rough=0.35)
    mesh_plane("POOL_bottom", px0, px1, py0, py1, -1.55, b)
    # water
    wm = mat("PBR_WATER") or bpy.data.materials.new("PBR_WATER")
    nt = wm.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bs.inputs["Base Color"].default_value = (0.025, 0.12, 0.13, 1)
    bs.inputs["Roughness"].default_value = 0.035
    bs.inputs["IOR"].default_value = 1.333
    bs.inputs["Transmission Weight"].default_value = 0.55
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 6.0
    nz.inputs["Detail"].default_value = 3.0
    nt.links.new(geo.outputs["Position"], nz.inputs["Vector"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.06
    bump.inputs["Distance"].default_value = 0.05
    nt.links.new(nz.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bs.inputs["Normal"])
    nt.links.new(bs.outputs["BSDF"], out.inputs["Surface"])
    water = mesh_plane("POOL_water", px0 + 0.06, px1 - 0.06, py0 + 0.06, py1 - 0.06, -0.40, wm)
    sm = water.modifiers.new("ripple", "SUBSURF")
    sm.levels = 3
    sm.render_levels = 3
    return water


def bed(name, x0, x1, y0, y1, ztop=-0.30):
    stone = mat("stone") or mat("stoneCap")
    h = 0.20
    w = 0.18
    zc = ztop - h / 2
    mesh_box(name + "_n", ((x0 + x1) / 2, y0, zc), (x1 - x0 + 2 * w, w, h), stone, bevel=0.015)
    mesh_box(name + "_s", ((x0 + x1) / 2, y1, zc), (x1 - x0 + 2 * w, w, h), stone, bevel=0.015)
    mesh_box(name + "_w", (x0, (y0 + y1) / 2, zc), (w, y1 - y0, h), stone, bevel=0.015)
    mesh_box(name + "_e", (x1, (y0 + y1) / 2, zc), (w, y1 - y0, h), stone, bevel=0.015)
    soil = mat("soil")
    mesh_plane(name + "_soil", x0 + 0.06, x1 - 0.06, y0 + 0.06, y1 - 0.06, ztop - 0.10, soil)


def _src(coll_name, obj_name):
    c = bpy.data.collections.get(coll_name)
    if not c:
        raise RuntimeError("missing collection " + coll_name)
    for o in c.all_objects:
        if o.name == obj_name:
            return o
    return c.all_objects[0]


def place(src, name, loc, rz=0.0, s=1.0, z=0.0):
    o = src.copy()
    o.data = src.data
    o.name = name
    o.location = (loc[0], loc[1], z)
    o.rotation_euler = (0, 0, rz)
    o.scale = (s, s, s)
    o.hide_render = False
    SITE.objects.link(o)
    return o


TREE = _src("tree_small_02_LOD1", "tree_small_02_LOD1")
SHRUBS = [o for o in bpy.data.collections["shrub_02_LOD1"].all_objects if o.type == "MESH"]
SMALL = [o for o in bpy.data.collections["shrub_01_LOD1"].all_objects if o.type == "MESH"]
FERNS = [o for o in bpy.data.collections["fern_02"].all_objects if o.type == "MESH"]


def greenery():
    # trees (varied scale + rotation)
    trees = [(-9.0, -8.6, 1.55, 0.4), (9.6, -8.2, 1.6, 2.1),
             (-10.3, 3.2, 1.45, 1.2), (10.2, 3.6, 1.5, 2.9),
             (-4.2, -14.2, 1.3, 0.7), (4.6, -14.5, 1.35, 3.6)]
    for i, (x, y, s, r) in enumerate(trees):
        place(TREE, f"TREE_{i:02d}", (x, y), rz=r, s=s, z=-0.5)

    # front beds
    bed("BED_front_L", -5.7, -2.4, -11.2, -8.3, -0.28)
    bed("BED_front_R", 2.4, 5.7, -11.2, -8.3, -0.28)
    bed("BED_side_E", 6.2, 7.8, -3.8, 2.6, -0.28)
    bed("BED_pool", -12.9, -12.4, -4.0, 1.0, -0.28)

    # shrubs in beds and along foundation
    spots = []
    for i in range(6):
        spots.append((-5.2 + 0.55 * i, -8.8, SHRUBS[(i * 2) % 4], 0.9 + 0.05 * i, 0.4 * i))
        spots.append((-5.2 + 0.55 * i, -10.7, SHRUBS[(i + 1) % 4], 1.0, 1.1 + 0.3 * i))
        spots.append((2.8 + 0.5 * i, -8.8, SHRUBS[(i + 2) % 4], 0.95, 0.8 + 0.4 * i))
        spots.append((2.8 + 0.5 * i, -10.7, SHRUBS[(i + 3) % 4], 0.9, 0.2 * i))
    spots += [(6.9, -3.0, SHRUBS[0], 0.9, 0.2), (7.1, -1.2, SHRUBS[1], 1.0, 1.1),
              (7.0, 0.6, SHRUBS[2], 0.95, 2.2), (6.9, 2.2, SHRUBS[3], 0.9, 3.0)]
    for i, (x, y, src, s, rz) in enumerate(spots):
        place(src, f"SHRUB_{i:02d}", (x, y), rz=rz, s=s, z=-0.34)

    # small perennials / ground cover
    for i in range(26):
        x = -5.5 + (i % 9) * 0.38 + (0.12 if i % 2 else 0)
        y = -10.9 + (i // 9) * 0.75
        place(SMALL[i % len(SMALL)], f"PLANT_L{i:02d}", (x, y), rz=i * 1.7, s=1.7, z=-0.36)
    for i in range(24):
        x = 2.6 + (i % 8) * 0.4
        y = -10.9 + (i // 8) * 0.8
        place(SMALL[(i + 3) % len(SMALL)], f"PLANT_R{i:02d}", (x, y), rz=i * 2.3, s=1.6, z=-0.36)
    for i in range(8):
        place(FERNS[i % len(FERNS)], f"FERN_{i:02d}", (-10.8 + 0.7 * i, 3.9), rz=i * 1.1, s=1.3, z=-0.48)
    for i in range(6):
        place(FERNS[(i + 2) % len(FERNS)], f"FERN_E{i:02d}", (7.0, -2.6 + i * 0.9), rz=i * 0.9, s=1.1, z=-0.48)

    # hedges: shrub_02 rows, overlapping for a continuous organic mass
    hedges = []
    for i in range(6):
        hedges.append((-12.0 + i * 1.8, -13.4, 1.0, i * 0.7))
    for i in range(6):
        hedges.append((2.0 + i * 1.8, -13.4, 1.0, i * 0.9 + 0.5))
    for i in range(11):
        hedges.append((-13.0, -12.4 + i * 1.7, 1.05, i * 0.8))
    for i in range(11):
        hedges.append((13.0, -12.4 + i * 1.7, 1.05, i * 0.6 + 1.2))
    for i in range(14):
        hedges.append((-12.4 + i * 1.75, 5.4, 1.0, i * 0.8 + 2.0))
    for i, (x, y, s, rz) in enumerate(hedges):
        place(SHRUBS[i % 4], f"HEDGE_{i:03d}", (x, y), rz=rz, s=s, z=-0.5)


def path_lights():
    metal = mat("metal") or mat("metal_black_matte")
    glow = bpy.data.materials.get("PBR_LIGHT") or bpy.data.materials.new("PBR_LIGHT")
    if not glow.node_tree.nodes.get("Principled BSDF"):
        flat_pbr(glow, (1.0, 0.82, 0.55), rough=0.4, emission=((1.0, 0.78, 0.45), 8.0))
    else:
        bs = glow.node_tree.nodes["Principled BSDF"]
        bs.inputs["Emission Color"].default_value = (1.0, 0.78, 0.45, 1)
        bs.inputs["Emission Strength"].default_value = 8.0
    pts = []
    for i, y in enumerate((-8.6, -11.0, -13.4)):
        for x in (-1.7, 1.7):
            mesh_box(f"BOLLARD_{i}_{x}", (x, y, -0.1), (0.09, 0.09, 0.8), metal, bevel=0.02)
            mesh_box(f"BOLLARD_GLOW_{i}_{x}", (x, y, 0.28), (0.10, 0.10, 0.06), glow)
    return pts


def entry_planters():
    stone = mat("stone") or mat("stoneCap")
    # replace the two white-ish concrete planters with stone ones + grasses
    for x in (-2.2, 2.2):
        mesh_box(f"PLANTER_{x}", (x, -5.5, -0.24), (1.0, 0.7, 0.5), stone, bevel=0.03)
        mesh_plane(f"PLANTER_SOIL_{x}", x - 0.42, x + 0.42, -5.78, -5.22, 0.0,
                   mat("soil"))
        for j in range(3):
            place(SMALL[(j * 2) % len(SMALL)], f"PLANTER_PLANT_{x}_{j}",
                  (x - 0.25 + j * 0.25, -5.5), rz=j * 1.2, s=1.55, z=0.0)


def cleanup_legacy():
    plantmats = {"plantA", "plantB", "plantC", "trunk", "stem", "leaf_a", "leaf_b", "leaf_c"}
    removed = 0
    from mathutils import Vector
    for o in list(bpy.data.objects):
        if o.type != "MESH":
            continue
        mats = {s.material.name for s in o.material_slots if s.material}
        if not (mats & plantmats):
            continue
        ws = [o.matrix_world @ Vector(c) for c in o.bound_box]
        cx = sum(v.x for v in ws) / 8
        cy = sum(v.y for v in ws) / 8
        if abs(cx) > 6.3 or cy < -5.2 or cy > 5.2:
            bpy.data.objects.remove(o, do_unlink=True)
            removed += 1
    # old site props that clash with the new design
    for n in ("mesh_6152", "mesh_6156", "mesh_6170", "mesh_6174"):
        o = bpy.data.objects.get(n)
        if o:
            bpy.data.objects.remove(o, do_unlink=True)
            removed += 1
    print("legacy removed", removed)


def build_site():
    cleanup_legacy()
    ground()
    pool()
    greenery()
    path_lights()
    entry_planters()
    print("SITE objects", len(SITE.objects))
