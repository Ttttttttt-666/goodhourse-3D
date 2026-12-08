"""Interior fill lighting for the archviz scene.

Usage:
    exec(open(r".../tools/render/lighting.py").read())
    setup_interior()
"""
import bpy
from mathutils import Vector

LIGHTS = bpy.data.collections.get("RIG_INTERIOR")


def _col():
    global LIGHTS
    if not LIGHTS or LIGHTS.name not in bpy.data.collections:
        LIGHTS = bpy.data.collections.get("RIG_INTERIOR") or bpy.data.collections.new("RIG_INTERIOR")
    if LIGHTS.name not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(LIGHTS)
    return LIGHTS


def setup_interior():
    c = _col()
    for o in list(c.objects):
        bpy.data.objects.remove(o, do_unlink=True)

    def pt(name, loc, energy=70):
        l = bpy.data.lights.new(name, "POINT")
        l.energy = energy
        l.color = (1.0, 0.86, 0.72)
        l.shadow_soft_size = 0.22
        o = bpy.data.objects.new(name, l)
        c.objects.link(o)
        o.location = loc

    def area(name, loc, target, sx, sy, energy, color=(1.0, 0.95, 0.88)):
        l = bpy.data.lights.new(name, "AREA")
        l.shape = "RECTANGLE"
        l.size = sx
        l.size_y = sy
        l.energy = energy
        l.color = color
        o = bpy.data.objects.new(name, l)
        c.objects.link(o)
        o.location = loc
        o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()

    pts = [(-4.0, -2.6, 2.7), (-4.0, 2.5, 2.7), (4.3, 3.0, 2.7), (4.3, -2.6, 2.7),
           (4.3, 0.4, 2.45), (-3.9, 1.0, 2.7), (0.0, -0.4, 2.7), (4.3, -2.6, 6.2),
           (-4.0, -2.5, 6.2), (4.2, 2.4, 6.0), (0.0, 3.6, 6.0), (0.0, -3.4, 6.0)]
    for i, p in enumerate(pts):
        pt("FILL_%02d" % i, p, 70)

    area("WIN_S_LIV", (-4.0, -4.03, 1.8), (-4.0, 0.0, 1.6), 4.0, 2.4, 260)
    area("WIN_S_BED", (4.2, -4.03, 1.8), (4.2, 0.0, 1.6), 3.0, 2.2, 220)
    area("WIN_N_KIT", (4.2, 4.13, 1.9), (4.2, 0.0, 1.6), 3.0, 2.0, 200)
    area("WIN_W_STUDY", (-5.73, 1.0, 1.9), (0.0, 1.0, 1.6), 2.2, 2.2, 170)
    for o in c.objects:
        o.data["base_energy"] = o.data.energy
    print("interior lights", len(c.objects))
    return c


def set_level(factor=1.0):
    """Scale every interior light; use ~0.35 for exterior shots, 1.0 for interiors."""
    c = _col()
    for o in c.objects:
        if o.type == "LIGHT":
            o.data.energy = o.data.get("base_energy", o.data.energy) * factor
    print("interior level", factor)
