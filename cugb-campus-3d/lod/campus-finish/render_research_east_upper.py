"""One editable-source static view of B010's verified near east segment; no .blend writes."""
from math import radians
from pathlib import Path
import sys

import bpy
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_research_east_upper import COL,basis,read_layers


def render_east_upper(scene,layers,folder,samples=26,width=865):
    _,e=basis(scene,layers)
    assert bpy.data.collections.get(COL)
    out=Path(folder).resolve()
    out.mkdir(parents=True,exist_ok=True)
    if scene.world is None:
        scene.world=bpy.data.worlds.new("科研楼校验 · 素色天空")
        scene.world.use_nodes=True
        b=scene.world.node_tree.nodes["Background"];b.inputs["Color"].default_value=(.328,.426,.529,1)
        b.inputs["Strength"].default_value=.62
    sun=scene.objects.get("主光 · 柔和日照")
    if not sun:
        sun=bpy.data.objects.new("科研楼校验光",bpy.data.lights.new("科研楼校验光","SUN"))
        scene.collection.objects.link(sun)
    sun.data.energy,sun.data.angle=2.25,radians(8.5)
    sun.rotation_euler=Vector((-.99,.46,-.78)).to_track_quat('-Z','Y').to_euler()
    cam=bpy.data.objects.new("科研楼 · 东返检视",bpy.data.cameras.new("科研楼东返检视"))
    scene.collection.objects.link(cam)
    scene.camera=cam
    cam.location=e.p(-11.0,37.4,18.7)
    cam.rotation_euler=(Vector(e.p(8.3,.075,24.9))-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.sensor_fit="HORIZONTAL"
    cam.data.lens=32.0
    cam.data.clip_end=500
    r=scene.render
    r.engine="CYCLES"
    scene.cycles.samples=samples
    scene.cycles.use_denoising=False
    scene.cycles.max_bounces=3
    scene.cycles.seed=2956
    r.resolution_percentage=100
    r.resolution_x=width
    r.resolution_y=round(width*.95)
    r.image_settings.file_format="JPEG"
    r.image_settings.quality=97
    r.filepath=str(out/"b010-east-upper.jpg")
    bpy.ops.render.render(write_still=True)


if __name__=="__main__":
    args=sys.argv[sys.argv.index("--")+1:]
    render_east_upper(bpy.context.scene,read_layers(args[0]),args[1],*map(int,args[2:]))
