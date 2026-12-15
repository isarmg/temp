"""Two static geometry previews: verified south plinth and its canopy/recess details."""
from math import radians
from pathlib import Path
import sys

import bpy
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_dorm18_south import SCOPE,frame,read_layers


def preview(scene,layers,folder):
    f,_=frame(layers)
    assert bpy.data.collections.get(SCOPE)
    dest=Path(folder).resolve()
    dest.mkdir(exist_ok=True,parents=True)
    world=bpy.data.worlds.new("学18局部检视 · 蓝灰晴天空")
    world.use_nodes=True
    node=world.node_tree.nodes["Background"]
    node.inputs["Color"].default_value=(.37,.50,.69,1)
    node.inputs["Strength"].default_value=.76
    scene.world=world
    floor=bpy.data.meshes.new("学18检视 · 素净临时地")
    floor.from_pydata([(-205,211,-.038),(-65,211,-.038),(-65,309,-.038),(-205,309,-.038)],[],[(0,1,2,3)])
    child=bpy.data.objects.new("学18检视素地",floor)
    scene.collection.objects.link(child)
    mat=bpy.data.materials.new("学18检视 · 微暖灰地")
    mat.diffuse_color=(.295,.291,.268,1)
    child.data.materials.append(mat)
    lamp=bpy.data.objects.new("学18检视 · 暖光",bpy.data.lights.new("学18检视 · 暖光","SUN"))
    scene.collection.objects.link(lamp)
    lamp.data.energy=2.0
    lamp.data.angle=radians(6.0)
    lamp.rotation_euler=Vector((-.41,.99,-.75)).to_track_quat('-Z','Y').to_euler()
    cam=bpy.data.objects.new("学18南门 · 静态相机",bpy.data.cameras.new("学18南门检视"))
    scene.collection.objects.link(cam)
    scene.camera=cam
    cam.data.clip_end=300
    scene.render.engine="CYCLES"
    scene.cycles.samples=42
    scene.cycles.use_denoising=False
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format="PNG"
    scene.render.film_transparent=False
    formats=(
        ("b013-south-width",(22.90,.28,11.48),(27.7,77.5,18.1),"ORTHO",47.2,(1160,770)),
        ("b013-south-recess",(22.87,.22,3.75),(26.70,14.40,3.08),"PERSP",28.0,(1110,770)),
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
        print("DORM18_PREVIEW",name,scene.render.filepath)


if __name__=="__main__":
    src,dest=sys.argv[sys.argv.index("--")+1:]
    preview(bpy.context.scene,read_layers(src),dest)
