import bpy, time, os, sys

OUT = r"C:/Users/13750/Desktop/计图大作业二-好房子/renders/preview/gpu_test.png"
sc = bpy.context.scene

sc.render.engine = 'CYCLES'
prefs = bpy.context.preferences.addons['cycles'].preferences
prefs.compute_device_type = 'OPTIX'
prefs.get_devices()
for d in prefs.devices:
    d.use = (d.type == 'OPTIX')
print("DEVICES:", [(d.name, d.type, d.use) for d in prefs.devices])

sc.cycles.device = 'GPU'
sc.cycles.samples = 8
sc.cycles.use_denoising = True
sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.render.resolution_x = 320
sc.render.resolution_y = 180
sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = 'PNG'
sc.render.filepath = OUT
sc.camera = bpy.data.objects['F_front']

t0 = time.time()
bpy.ops.render.render(write_still=True)
dt = time.time() - t0
print("RENDER_TIME %.2fs" % dt)
print("EXISTS", os.path.exists(OUT), os.path.getsize(OUT) if os.path.exists(OUT) else 0)
