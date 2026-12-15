"""Two static geometry previews: verified west wall and its west-facing readable plate."""
from math import radians
from pathlib import Path
import sys

import bpy
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_teach2_west import SCOPE,frame,read_layers


def preview(scene,layers,folder):
    f,_=frame(layers)
    assert bpy.data.collections.get(SCOPE)
    dest=Path(folder).resolve()
    dest.mkdir(exist_ok=True,parents=True)
    world=bpy.data.worlds.new("教2局部检视 · 蓝灰晴天空")
    world.use_nodes=True
    node=world.node_tree.nodes["Background"]
    node.inputs["Color"].default_value=(.37,.50,.69,1)
    node.inputs["Strength"].default_value=.76
    scene.world=world
    floor=bpy.data.meshes.new("教2检视 · 素净临时地")
    floor.from_pydata([(309,139,-.020),(473,139,-.020),(473,248,-.020),(309,248,-.020)],[],[(0,1,2,3)])
    child=bpy.data.objects.new("教2检视素地",floor)
    scene.collection.objects.link(child)
    mat=bpy.data.materials.new("教2检视 · 微暖灰地")
    mat.diffuse_color=(.295,.291,.268,1)
    child.data.materials.append(mat)
    lamp=bpy.data.objects.new("教2检视 · 暖光",bpy.data.lights.new("教2检视 · 暖光","SUN"))
    scene.collection.objects.link(lamp)
    lamp.data.energy=2.0
    lamp.data.angle=radians(6.0)
    lamp.rotation_euler=Vector((.92,-.38,-.83)).to_track_quat('-Z','Y').to_euler()
    cam=bpy.data.objects.new("教2西面 · 静态相机",bpy.data.cameras.new("教2西面检视"))
    scene.collection.objects.link(cam)
    scene.camera=cam
    cam.data.clip_end=300
    scene.render.engine="CYCLES"
    scene.cycles.samples=30
    scene.cycles.use_denoising=False
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format="PNG"
    scene.render.film_transparent=False
    formats=(
        ("b009-west-width",(15.51,.16,7.69),(23.4,66.1,10.91),"ORTHO",36.9,(1130,730)),
        ("b009-west-nameplate",(28.90,.16,5.78),(26.91,13.8,6.91),"ORTHO",3.62,(830,554)),
    )
    for name,p,q,typ,k,(sx,sy) in formats:
        a,b=f.p(*p),f.p(*q)
        cam.location=b
        cam.rotation_euler=(a-b).to_track_quat('-Z','Y').to_euler()
        cam.data.type=typ
        if typ=="ORTHO":cam.data.ortho_scale=k
        else:cam.data.lens=k
        scene.render.resolution_x=sx
        scene.render.resolution_y=sy
        scene.render.filepath=str(dest/(name+".png"))
        bpy.ops.render.render(write_still=True)
        print("TEACH2_PREVIEW",name,scene.render.filepath)


if __name__=="__main__":
    src,dest=sys.argv[sys.argv.index("--")+1:]
    preview(bpy.context.scene,read_layers(src),dest)
