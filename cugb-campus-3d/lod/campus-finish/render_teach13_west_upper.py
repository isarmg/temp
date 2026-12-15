"""One nonpersistent static check from SW, in the assembled scene; no saved camera changes.
blender -b MODEL.blend -t 2 -P render_teach13_west_upper.py -- LAYERS.json.gz OUTPUT_DIR [samples] [width]
"""
import sys
from pathlib import Path
from math import radians
import bpy
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_teach13_west_upper import frame, read_layers, SCOPE


def render_west(scene, layers, directory, samples=24, width=720):
    _,e,_,_ = frame(scene,layers)
    assert bpy.data.collections.get(SCOPE)
    directory = Path(directory).resolve()
    directory.mkdir(parents=True,exist_ok=True)
    sun = scene.objects.get("主光 · 柔和日照")
    if not sun:
        sun = bpy.data.objects.new("QA Sun",bpy.data.lights.new("QA Sun","SUN"))
        scene.collection.objects.link(sun)
        sun.data.energy = 2.4
        sun.data.angle = radians(9)
    sun.rotation_euler = Vector((1.04,.60,-.80)).to_track_quat('-Z','Y').to_euler()
    cam = bpy.data.objects.new("教13西高廊局部 QA",bpy.data.cameras.new("西上廊预览"))
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam.location = e.p(31.5,26.5,14.2)
    cam.rotation_euler = (Vector(e.p(18.5,0,14.2))-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.sensor_fit = "HORIZONTAL"
    cam.data.sensor_width = 36
    cam.data.lens = 26.5
    cam.data.shift_y = .073
    cam.data.clip_end = 1200
    r=scene.render
    r.engine="CYCLES"
    scene.cycles.samples = samples
    scene.cycles.max_bounces = 3
    scene.cycles.use_denoising = False
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = .025
    scene.cycles.seed = 1144
    r.use_persistent_data = False
    r.use_border = False
    r.film_transparent = False
    r.image_settings.file_format = "JPEG"
    r.image_settings.quality = 97
    r.image_settings.color_mode = "RGB"
    r.resolution_percentage = 100
    r.resolution_x = width
    r.resolution_y = round(width*1.09)
    r.filepath = str(directory/"b011-west-upper.jpg")
    bpy.ops.render.render(write_still=True)


if __name__=="__main__":
    argv = sys.argv[sys.argv.index("--")+1:]
    render_west(bpy.context.scene,read_layers(argv[0]),argv[1],*map(int,argv[2:]))
