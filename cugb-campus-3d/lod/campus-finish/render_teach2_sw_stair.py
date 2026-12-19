"""Render a temporary isolated view of the editable B009 south-west stair."""
import gzip
import json
from pathlib import Path
import sys
import bpy
from mathutils import Vector

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent),str(HERE.parent.parent)]
from refine_teach2_sw_stair import check_teach2_sw_stair, edge


def prepare_isolated_view(scene, code, e):
    root, = (ob for ob in scene.objects if ob.get("档案编号")==code)
    include={root,*root.children_recursive}
    for ob in scene.objects:
        if ob not in include:
            ob.hide_render=True
    bpy.ops.mesh.primitive_plane_add(size=80,location=e.p(8,6,-.020))
    ground=bpy.context.object
    ground.name="仅渲染：浅灰地面"
    mat=bpy.data.materials.new("仅渲染：浅灰铺装");mat.use_nodes=True
    shader=mat.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value=(.36,.35,.32,1)
    shader.inputs["Roughness"].default_value=.9
    ground.data.materials.append(mat)


def render(dest):
    scene=bpy.context.scene
    with gzip.open(HERE.parent/"conference-east/scope-layers.json.gz","rt") as f:
        data=json.load(f)
    print("B009",check_teach2_sw_stair(scene,data),flush=True)
    e=edge(data);prepare_isolated_view(scene,"B009",e)
    sun=bpy.data.lights.new("局部阳光","SUN");sun.energy=2.3;sun.angle=.12
    lamp=bpy.data.objects.new("局部阳光",sun);scene.collection.objects.link(lamp)
    lamp.rotation_euler=Vector((.48,.61,-.64)).to_track_quat("-Z","Y").to_euler()
    world=bpy.data.worlds.new("局部天空");world.use_nodes=True;scene.world=world
    world.node_tree.nodes.get("Background").inputs["Color"].default_value=(.44,.46,.51,1)
    world.node_tree.nodes.get("Background").inputs["Strength"].default_value=.68
    cam=bpy.data.objects.new("教2钢梯局部",bpy.data.cameras.new("教2钢梯局部"))
    scene.collection.objects.link(cam);scene.camera=cam
    cam.location=e.p(19.5,9.7,3.45)
    cam.rotation_euler=(Vector(e.p(10.35,.7,1.73))-cam.location).to_track_quat("-Z","Y").to_euler()
    cam.data.type="ORTHO";cam.data.ortho_scale=11.5;cam.data.clip_end=180
    scene.render.engine="CYCLES";scene.cycles.samples=48;scene.cycles.use_denoising=False
    scene.render.resolution_x,scene.render.resolution_y=1300,800
    scene.render.resolution_percentage=100;scene.render.use_border=False
    scene.render.image_settings.file_format="PNG";scene.render.filepath=str(Path(dest).resolve())
    bpy.ops.render.render(write_still=True)


if __name__=="__main__":
    render(sys.argv[sys.argv.index("--")+1])
