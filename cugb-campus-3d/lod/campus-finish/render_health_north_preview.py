"""Two neutral static renders from the reopened B031 exterior fixture."""
from math import radians
from pathlib import Path
import sys

import bpy
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_dorm18_south import read_layers
from refine_health_north import SCOPE, frame


def view(s,full,folder):
    f,_=frame(full)
    assert bpy.data.collections.get(SCOPE)
    dest=Path(folder).resolve()
    dest.mkdir(exist_ok=True,parents=True)
    sky=bpy.data.worlds.new("校医院北墙检视天光")
    sky.use_nodes=True
    node=sky.node_tree.nodes["Background"]
    node.inputs["Color"].default_value=(.47,.55,.67,1)
    node.inputs["Strength"].default_value=.84
    s.world=sky
    mesh=bpy.data.meshes.new("校医院北墙独立检视临时地坪")
    mesh.from_pydata([f.p(x,d,-.020) for x,d in ((-25,-28),(-25,73),(70,73),(70,-28))],[],[(0,1,2,3)])
    g=bpy.data.objects.new(mesh.name,mesh)
    s.collection.objects.link(g)
    stone=bpy.data.materials.new("校医院北墙独立检视素材")
    stone.use_nodes=True
    shader=stone.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value=(.249,.257,.246,1)
    g.data.materials.append(stone)
    sun=bpy.data.objects.new("校医院北墙局部日光",bpy.data.lights.new("校医院北墙局部日光","SUN"))
    s.collection.objects.link(sun)
    sun.data.energy=1.78
    sun.data.angle=radians(8.3)
    sun.rotation_euler=Vector((.58,-.77,-.92)).to_track_quat('-Z','Y').to_euler()
    cam=bpy.data.objects.new("北墙正视检验",bpy.data.cameras.new("北墙正视检验"))
    s.collection.objects.link(cam)
    s.camera=cam
    cam.data.clip_end=170
    cam.data.type="ORTHO"
    s.render.engine="CYCLES"
    s.cycles.samples=25
    s.cycles.use_denoising=False
    s.render.resolution_percentage=100
    s.render.image_settings.file_format="PNG"
    for label,p,q,k,(rx,ry) in (
       ("b031-north-frontal",(22.43,-.03,5.1),(22.43,51.9,5.12),51.6,(1350,440)),
       ("b031-north-detail",(30.1,-.08,4.62),(27.4,20.3,5.7),14.8,(1000,657)),
    ):
        a,b=f.p(*p),f.p(*q)
        cam.location=b
        cam.rotation_euler=(a-b).to_track_quat('-Z','Y').to_euler()
        cam.data.ortho_scale=k
        s.render.resolution_x,s.render.resolution_y=rx,ry
        s.render.filepath=str(dest/(label+".png"))
        bpy.ops.render.render(write_still=True)
        print("HEALTH_NORTH_PREVIEW",s.render.filepath)

if __name__=="__main__":
    full,dst=sys.argv[sys.argv.index("--")+1:]
    view(bpy.context.scene,read_layers(full),dst)
