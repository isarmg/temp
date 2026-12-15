"""Static geometry QA renders of the edited B007 west end and its documented canopy; do not save the scene."""
from math import radians
from pathlib import Path
import sys

import bpy
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_teach1_west import SCOPE,frame,read_layers


def render(scene,layers,dest):
    f,_=frame(layers)
    assert bpy.data.collections.get(SCOPE)
    target=Path(dest).resolve()
    target.mkdir(exist_ok=True,parents=True)
    world=bpy.data.worlds.new("教1西墙校验 · 蓝灰天空")
    world.use_nodes=True
    bg=world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value=(.32,.425,.59,1)
    bg.inputs["Strength"].default_value=.57
    scene.world=world
    mesh=bpy.data.meshes.new("素色地面")
    mesh.from_pydata([(257,208,-.020),(491,208,-.020),(491,379,-.020),(257,379,-.020)],[],[(0,1,2,3)])
    floor=bpy.data.objects.new("西墙局部检视素地",mesh)
    scene.collection.objects.link(floor)
    mat=bpy.data.materials.new("地面 · 实景外独立校验底")
    mat.diffuse_color=(.260,.266,.256,1)
    floor.data.materials.append(mat)
    sun=bpy.data.objects.new("西墙校验太阳",bpy.data.lights.new("西墙校验太阳","SUN"))
    scene.collection.objects.link(sun)
    sun.data.energy=2.15
    sun.data.angle=radians(7.5)
    sun.rotation_euler=Vector((.91,-.39,-1.18)).to_track_quat('-Z','Y').to_euler()
    camera=bpy.data.objects.new("教1西墙 · 局部校验相机",bpy.data.cameras.new("西短面正视"))
    scene.collection.objects.link(camera)
    scene.camera=camera
    camera.data.type="ORTHO"
    camera.data.clip_end=300.
    scene.render.engine="CYCLES"
    scene.cycles.samples=38
    scene.cycles.use_denoising=False
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format="PNG"
    scene.render.film_transparent=False
    scenes=[
       ("b007-west-full",(13.51,.09,6.64),(20.62,48.2,9.66),30.8,(1120,720)),
       ("b007-west-canopy",(16.89,.38,2.91),(19.,16.9,4.17),13.2,(900,635)),
    ]
    scene.frame_set(1)
    for key,aim,pos,scale,(w,h) in scenes:
        p,q=f.p(*pos),f.p(*aim)
        camera.location=p
        camera.rotation_euler=(q-p).to_track_quat('-Z','Y').to_euler()
        camera.data.ortho_scale=scale
        scene.render.resolution_x=w
        scene.render.resolution_y=h
        scene.render.filepath=str(target/(key+".png"))
        bpy.ops.render.render(write_still=True)
        print("TEACH1_WEST_PREVIEW",key,scene.render.filepath)


if __name__=="__main__":
    src,dest=sys.argv[sys.argv.index("--")+1:]
    render(bpy.context.scene,read_layers(src),dest)
