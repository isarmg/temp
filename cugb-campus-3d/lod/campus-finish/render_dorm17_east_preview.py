"""Static geometry QA renders of the edited B021 east wall; do not save the scene."""
from math import radians
from pathlib import Path
import sys

import bpy
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_dorm17_east import PLAQUE_U,PLAQUE_Z,SCOPE,frame,read_layers


def render(scene,layers,dest):
    f,_=frame(layers)
    assert bpy.data.collections.get(SCOPE)
    target=Path(dest).resolve()
    target.mkdir(exist_ok=True,parents=True)
    world=bpy.data.worlds.new("学17东墙校验 · 蓝灰天空")
    world.use_nodes=True
    bg=world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value=(.32,.425,.59,1)
    bg.inputs["Strength"].default_value=.57
    scene.world=world
    mesh=bpy.data.meshes.new("素色地面")
    mesh.from_pydata([(21,213,-.020),(155,213,-.020),(155,372,-.020),(21,372,-.020)],[],[(0,1,2,3)])
    floor=bpy.data.objects.new("东墙局部检视素地",mesh)
    scene.collection.objects.link(floor)
    mat=bpy.data.materials.new("地面 · 实景外独立校验底")
    mat.diffuse_color=(.260,.266,.256,1)
    floor.data.materials.append(mat)
    sun=bpy.data.objects.new("东墙校验太阳",bpy.data.lights.new("东墙校验太阳","SUN"))
    scene.collection.objects.link(sun)
    sun.data.energy=2.15
    sun.data.angle=radians(7.5)
    sun.rotation_euler=Vector((-.85,.73,-1.28)).to_track_quat('-Z','Y').to_euler()
    camera=bpy.data.objects.new("学17东墙 · 局部校验相机",bpy.data.cameras.new("东长墙正视"))
    scene.collection.objects.link(camera)
    scene.camera=camera
    camera.data.type="ORTHO"
    camera.data.clip_end=300.
    scene.render.engine="CYCLES"
    scene.cycles.samples=48
    scene.cycles.use_denoising=False
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format="PNG"
    scene.render.film_transparent=False
    scenes=[
       ("b021-east-full",(17.0,0.,25.1),(-1.8,94.,31.6),56.7,(990,1050)),
       ("b021-east-number",(1.65,0.,7.19),(-2.,16.5,8.20),3.9,(730,505)),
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
        print("DORM17_PREVIEW",key,scene.render.filepath)


if __name__=="__main__":
    src,dest=sys.argv[sys.argv.index("--")+1:]
    render(bpy.context.scene,read_layers(src),dest)
