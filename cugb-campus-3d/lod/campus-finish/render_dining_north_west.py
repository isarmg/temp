"""Render the actual B036 north-lower wing from a downloaded campus blend."""
import gzip
import json
from math import radians
from pathlib import Path
import sys
import bpy
from mathutils import Vector

r=Path(__file__).resolve().parent
sys.path[:0]=[str(r),str(r.parent),str(r.parent.parent)]
from refine_dining_b036 import Facade
from check_dining_b036 import check_north_west_ribs

def render(dest):
    scene=bpy.context.scene
    layers=json.load(gzip.open(r.parent/"conference-east/scope-layers.json.gz","rt"))
    print("B036",json.dumps(check_north_west_ribs(scene,layers)),flush=True)
    a=next(x for x in layers["buildings"] if x["archive_code"]=="B036")["polygon"][0]
    e=Facade(a[0],a[7])
    # Keep unrelated buildings and old lights from occluding this vignette.
    root, = (ob for ob in scene.objects if ob.get("档案编号")=="B036")
    include={root,*root.children_recursive}
    for obj in scene.objects:
        if obj not in include:
            obj.hide_render=True
    bpy.ops.mesh.primitive_plane_add(size=90,location=e.point(28.7,5.5,.084))
    ground=bpy.context.object
    material=bpy.data.materials.new("仅渲染：B036中性地面")
    material.diffuse_color=(.43,.41,.36,1)
    ground.data.materials.append(material)
    sun=bpy.data.lights.new("B036 局部暖光","SUN");sun.angle=radians(7);sun.energy=2.1
    lamp=bpy.data.objects.new("B036 局部暖光",sun);scene.collection.objects.link(lamp)
    lamp.rotation_euler=Vector((.58,-.63,-.54)).to_track_quat('-Z','Y').to_euler()
    world=bpy.data.worlds.new("B036 局部天空");world.use_nodes=True
    node=world.node_tree.nodes["Background"]
    node.inputs["Color"].default_value=(.34,.44,.60,1)
    node.inputs["Strength"].default_value=.59;scene.world=world
    cam=bpy.data.objects.new("B036 北墙局部视图",bpy.data.cameras.new("B036 北墙局部视图"))
    scene.collection.objects.link(cam);scene.camera=cam
    cam.location=e.point(28.4,24.8,8.5)
    cam.rotation_euler=(e.point(28.7,.15,5.65)-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.clip_end=300
    cam.data.lens=27.5
    scene.render.engine="CYCLES";scene.cycles.samples=56;scene.cycles.use_denoising=False
    scene.render.resolution_percentage=100;scene.render.use_border=False
    scene.render.resolution_x,scene.render.resolution_y=1140,750
    scene.render.image_settings.file_format="PNG"
    scene.render.filepath=str(Path(dest).resolve())
    bpy.ops.render.render(write_still=True)

if __name__=="__main__": render(sys.argv[sys.argv.index("--")+1])
