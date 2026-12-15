"""Single in-memory north audit view. Never saves or hides scene objects.
blender -b MODEL.blend -t 2 --python-exit-code 3 -P render_library_north.py -- DIRECTORY [samples] [width]
"""
from pathlib import Path
import sys
import bpy
from mathutils import Vector


def main():
    args = sys.argv[sys.argv.index("--")+1:]
    out = Path(args[0]).resolve()
    out.mkdir(exist_ok=True,parents=True)
    sc = bpy.context.scene
    key = sc.objects.get("主光 · 柔和日照")
    if key:
        key.rotation_euler = Vector((.38,-1.27,-.77)).to_track_quat('-Z','Y').to_euler()
    cam = sc.objects["图书馆 · 南向阶梯"]
    sc.camera = cam
    cam.location = Vector((236.94,229.74,7.58))
    cam.rotation_euler = (Vector((237.02,215.78,7.58))-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.clip_start = .1
    cam.data.clip_end = 1000
    cam.data.lens = 35.0
    cam.data.sensor_width = 36
    cam.data.sensor_fit = "HORIZONTAL"
    cam.data.shift_x = 0
    cam.data.shift_y = .115
    sc.render.engine = "CYCLES"
    sc.cycles.samples = int(args[1]) if len(args)>1 else 24
    sc.cycles.max_bounces = 3
    sc.cycles.use_denoising = False
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = .031
    sc.cycles.seed = 2674
    r = sc.render
    r.use_persistent_data = False
    r.use_border = False
    r.film_transparent = False
    r.image_settings.file_format = "JPEG"
    r.image_settings.quality = 97
    r.image_settings.color_mode = "RGB"
    r.resolution_percentage = 100
    r.resolution_x = int(args[2]) if len(args)>2 else 960
    r.resolution_y = round(r.resolution_x*.91)
    r.filepath = str(out/"b016-north-west.jpg")
    bpy.ops.render.render(write_still=True)


if __name__=="__main__":
    main()
