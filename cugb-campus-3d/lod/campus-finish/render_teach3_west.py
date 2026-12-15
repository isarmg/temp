"""Static, west-normal facade readback. Rendering does not save the input .blend."""
import sys
from math import radians
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_teach3_west import COL,reference,read_layers


def render_west(scene,layers,target,samples=26,width=980):
    _,e=reference(scene,layers)
    assert bpy.data.collections.get(COL)
    target=Path(target).resolve();target.mkdir(parents=True,exist_ok=True)
    if scene.world is None:
        world=scene.world=bpy.data.worlds.new("西立面正视校验 · 天空")
        world.use_nodes=True
        background=world.node_tree.nodes.get("Background")
        background.inputs["Color"].default_value=(.279,.408,.548,1)
        background.inputs["Strength"].default_value=.62
    sun=scene.objects.get("主光 · 柔和日照")
    if not sun:
        sun=bpy.data.objects.new("西面校验日光",bpy.data.lights.new("西面校验日光","SUN"))
        scene.collection.objects.link(sun)
    sun.data.energy=2.38
    sun.data.angle=radians(8.5)
    sun.rotation_euler=Vector((1.05,.51,-.67)).to_track_quat('-Z','Y').to_euler()
    cam=bpy.data.objects.new("教3西面 · 正视",bpy.data.cameras.new("西面立面检视"))
    scene.collection.objects.link(cam)
    scene.camera=cam
    cam.location=e.p(e.l/2,25.2,7.62)
    cam.rotation_euler=Vector((-e.nx,-e.ny,0)).to_track_quat('-Z','Y').to_euler()
    cam.data.type="ORTHO"
    cam.data.ortho_scale=28.83
    cam.data.clip_end=500
    r=scene.render
    r.engine="CYCLES"
    scene.cycles.samples=samples
    scene.cycles.use_denoising=False
    scene.cycles.max_bounces=3
    scene.cycles.seed=4570
    r.resolution_percentage=100
    r.resolution_x=width
    r.resolution_y=round(width*.597)
    r.image_settings.file_format="JPEG"
    r.image_settings.quality=97
    r.filepath=str(target/"b008-west-elevation.jpg")
    bpy.ops.render.render(write_still=True)


if __name__=="__main__":
    args=sys.argv[sys.argv.index("--")+1:]
    render_west(bpy.context.scene,read_layers(args[0]),args[1],*map(int,args[2:]))
