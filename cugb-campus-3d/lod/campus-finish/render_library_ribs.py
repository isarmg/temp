"""One NW static QA view, no edits saved to the Blender scene.
blender -b MODEL.blend -t 2 --python-exit-code 3 -P render_library_ribs.py -- DIRECTORY [samples] [width]
"""
from pathlib import Path
from math import radians,sin,cos
import sys
import bpy
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_library_ribs import frame


def main():
    args = sys.argv[sys.argv.index("--")+1:]
    out = Path(args[0]).resolve()
    out.mkdir(exist_ok=True,parents=True)
    sc = bpy.context.scene
    root,u,v,x,y = frame(sc)
    key = sc.objects.get("主光 · 柔和日照")
    if key:
        key.rotation_euler = Vector((1.09,-.23,-.85)).to_track_quat('-Z','Y').to_euler()
    cam = sc.objects["图书馆 · 南向阶梯"]
    sc.camera = cam
    cam.location = root.matrix_world @ (-(x+10)*u+(y+6)*v+Vector((0,0,6.2)))
    theta = radians(40)
    cam.rotation_euler = (u*sin(theta)-v*cos(theta)).to_track_quat('-Z','Y').to_euler()
    cam.data.clip_start = .1
    cam.data.clip_end = 1000
    cam.data.lens = 34.0
    cam.data.sensor_width = 36
    cam.data.sensor_fit = "HORIZONTAL"
    cam.data.shift_x = 0
    cam.data.shift_y = .264
    sc.render.engine = "CYCLES"
    sc.cycles.samples = int(args[1]) if len(args)>1 else 40
    sc.cycles.max_bounces = 3
    sc.cycles.use_denoising = False
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = .031
    sc.cycles.seed = 2675
    r = sc.render
    r.use_persistent_data = False
    r.use_border = False
    r.film_transparent = False
    r.image_settings.file_format = "JPEG"
    r.image_settings.quality = 97
    r.image_settings.color_mode = "RGB"
    r.resolution_percentage = 100
    r.resolution_x = int(args[2]) if len(args)>2 else 608
    r.resolution_y = round(r.resolution_x*1.25)
    r.filepath = str(out/"b016-nw-ribs.jpg")
    bpy.ops.render.render(write_still=True)


if __name__=="__main__":
    main()
