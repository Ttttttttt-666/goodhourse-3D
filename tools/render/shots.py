"""Final shot definitions for the house archviz project."""
import bpy
from mathutils import Vector

ROOT = r"C:\Users\13750\Desktop\计图大作业二-好房子"

EXTERIOR_CAMS = {
    "E01_front34_day":   ((14.0, -19.5, 2.20), (0.0, -2.4, 3.2), 40),
    "E02_front_elev":    ((0.0, -23.5, 1.65), (0.0, 0.0, 3.4), 50),
    "E03_entry_day":     ((-1.2, -12.6, 1.62), (0.0, -4.2, 2.05), 25),
    "E04_rear34_day":    ((13.5, 16.5, 2.40), (0.0, 2.2, 3.2), 38),
    "E05_courtyard_day": ((-15.5, -10.5, 2.70), (-7.8, -0.6, 0.8), 28),
    "E06_aerial_day":    ((17.0, -24.0, 13.0), (0.0, -2.0, 1.5), 35),
    "E07_front34_sunset": ((14.0, -19.5, 2.20), (0.0, -2.4, 3.2), 40),
    "E08_front34_cloudy": ((14.0, -19.5, 2.20), (0.0, -2.4, 3.2), 40),
}

INTERIOR_CAMS = {
    "I01_living":   ((-2.0, 1.0, 1.55), (-5.3, -3.0, 1.15), 20),
    "I02_dining":   ((-1.4, 0.6, 1.55), (-5.3, 3.6, 1.20), 22),
    "I03_kitchen":  ((3.90, 2.50, 1.55), (5.35, 4.20, 1.05), 18),
    "I04_bedroom":  ((1.90, -3.60, 1.50), (5.40, -1.20, 1.10), 20),
    "I05_bathroom": ((3.55, 0.25, 1.62), (5.30, -0.45, 1.05), 16),
}

HIDE_EXT = ['mesh_2654', 'mesh_2661', 'mesh_2668', 'mesh_2675', 'mesh_2682',
            'mesh_4075', 'mesh_4082', 'mesh_4089', 'mesh_4096', 'mesh_4103',
            'mesh_4110', 'mesh_4117']


def hide_downlights(hide=True):
    for n in HIDE_EXT:
        o = bpy.data.objects.get(n)
        if o:
            o.hide_render = hide


def setup_env(rig, mode="day"):
    ENV = rig.ENV_CFG
    if mode == "day":
        ENV["day"].update(strength=0.70, sun_energy=5.0, rot=3.0, exposure=0.20)
    elif mode == "cloudy":
        ENV["cloudy"].update(strength=1.05, sun_energy=1.4, exposure=0.35)
    elif mode == "sunset":
        ENV["sunset"].update(strength=0.95, sun_energy=3.2, exposure=0.10)
    rig.setup_world(env=mode)
    bpy.context.scene.view_settings.exposure = ENV[mode]["exposure"]
