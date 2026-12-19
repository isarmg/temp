"""Render the actual B029 south bay without changing the .blend."""
import gzip
import json
from pathlib import Path
import sys

import bpy
from mathutils import Vector

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent),str(HERE.parent.parent)]
from refine_teach4_south_narrow import check_teach4_south_narrow,facade


def render(dest):
    scene=bpy.context.scene
    with gzip.open(HERE.parent/"conference-east/scope-layers.json.gz","rt") as stream:
        data=json.load(stream)
    print(check_teach4_south_narrow(scene,data),flush=True)
    root,=(o for o in scene.objects if o.get("档案编号")=="B029")
    members={root,*root.children_recursive}
    for ob in scene.objects:
        if ob not in members:
            ob.hide_render=True
    edge=facade(data)
    bpy.ops.mesh.primitive_plane_add(size=70,location=edge.xyz(12,7,-.020))
    ground=bpy.context.object
    material=bpy.data.materials.new("临时预览地坪")
    material.diffuse_color=(.32,.34,.32,1)
    ground.data.materials.append(material)
    sun=bpy.data.lights.new("局部天空阳光","SUN")
    sun.energy=2.1
    sun.angle=.16
    l=bpy.data.objects.new("局部天空阳光",sun)
    scene.collection.objects.link(l)
    l.rotation_euler=Vector((.40,.61,-.68)).to_track_quat("-Z","Y").to_euler()
    world=bpy.data.worlds.new("局部预览环境")
    world.use_nodes=True
    scene.world=world
    node=world.node_tree.nodes.get("Background")
    node.inputs["Color"].default_value=(.52,.59,.69,1)
    node.inputs["Strength"].default_value=.63
    cam=bpy.data.objects.new("教4南小门及竖轴",bpy.data.cameras.new("教4南小门及竖轴"))
    scene.collection.objects.link(cam)
    scene.camera=cam
    cam.location=edge.xyz(8,17,8.00)
    cam.rotation_euler=(edge.xyz(11.8,0,7.35)-cam.location).to_track_quat("-Z","Y").to_euler()
    cam.data.type="ORTHO"
    cam.data.ortho_scale=17.0
    scene.render.engine="CYCLES"
    scene.cycles.samples=35
    scene.cycles.use_denoising=False
    scene.render.resolution_x=1000
    scene.render.resolution_y=1100
    scene.render.resolution_percentage=100
    scene.render.use_border=False
    scene.render.image_settings.file_format="PNG"
    scene.render.filepath=str(Path(dest).resolve())
    bpy.ops.render.render(write_still=True)


if __name__=="__main__":
    render(sys.argv[sys.argv.index("--")+1])
