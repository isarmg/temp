"""Make a SW corner static preview; never saves or edits the user's blend file."""
import sys
from math import radians
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_teach13_sw_openings import COL,SOUTH,Z_ROUND,reference,read_layers


def render_corner(scene,layers,out,samples=26,width=800):
    _,faces = reference(scene,layers)
    e,_ = faces[SOUTH]
    assert bpy.data.collections.get(COL)
    out = Path(out).resolve()
    out.mkdir(parents=True,exist_ok=True)
    sun = scene.objects.get("主光 · 柔和日照")
    if not sun:
        sun = bpy.data.objects.new("QA sun",bpy.data.lights.new("QA sun","SUN"))
        scene.collection.objects.link(sun)
        sun.data.energy,sun.data.angle = 2.5,radians(10)
    sun.rotation_euler = Vector((.91,.65,-.69)).to_track_quat('-Z','Y').to_euler()
    cam = bpy.data.objects.new("教13西南角局部 QA",bpy.data.cameras.new("两片不同朝向"))
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam.location = e.p(-16.2,20.2,24.7)
    cam.rotation_euler = (Vector(e.p(.32,-.96,Z_ROUND-2.43))-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.sensor_fit,cam.data.sensor_width,cam.data.lens = "HORIZONTAL",36.,40.
    cam.data.clip_end = 1200
    r=scene.render
    r.engine="CYCLES"
    scene.cycles.samples=samples
    scene.cycles.max_bounces=3
    scene.cycles.use_denoising=False
    scene.cycles.use_adaptive_sampling=True
    scene.cycles.adaptive_threshold=.025
    scene.cycles.seed=1243
    r.use_persistent_data=False
    r.use_border=False
    r.film_transparent=False
    r.image_settings.file_format="JPEG"
    r.image_settings.quality=97
    r.image_settings.color_mode="RGB"
    r.resolution_percentage=100
    r.resolution_x=width
    r.resolution_y=round(width*.86)
    r.filepath=str(out/"b011-sw-openings.jpg")
    bpy.ops.render.render(write_still=True)


if __name__=="__main__":
    args = sys.argv[sys.argv.index("--")+1:]
    render_corner(bpy.context.scene,read_layers(args[0]),args[1],*map(int,args[2:]))
