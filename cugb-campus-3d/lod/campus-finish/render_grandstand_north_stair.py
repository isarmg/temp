"""Render the actual B095 north stair from the built Blender file without editing it."""
from pathlib import Path
import sys
import gzip
import json
import bpy
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_grandstand_north_stair import check_grandstand_north_stair
from refine_grandstand_north_stair import CODE, KEY

def render(output):
    s=next(s for s in bpy.data.scenes if s.name.startswith("主场景"))
    bpy.context.window.scene=s
    lod=Path(__file__).resolve().parent.parent
    data=json.load(gzip.open(lod/"conference-east"/"scope-layers.json.gz","rt"))
    print(check_grandstand_north_stair(s,data),flush=True)
    root=next(o for o in s.objects if o.get("档案编号")==CODE and o.get("地图ID")==KEY)
    keep={root,*root.children_recursive}
    surface=("OSM 校园地表","校园与街区模型底板","西运动场 · ","西场","西田径场")
    for o in s.objects:
        if o not in keep and not o.name.startswith(surface):
            o.hide_render=True

    w=bpy.data.worlds.new("北端外梯预览天空")
    w.use_nodes=True;s.world=w
    bg=w.node_tree.nodes["Background"]
    bg.inputs[0].default_value=(.54,.68,.86,1)
    bg.inputs[1].default_value=.65
    sun=bpy.data.lights.new("北端外梯预览日光","SUN")
    sun.energy=2.4;sun.angle=.20
    lamp=bpy.data.objects.new(sun.name,sun);s.collection.objects.link(lamp)
    lamp.rotation_euler=Vector((.28,-.58,-.76)).to_track_quat("-Z","Y").to_euler()
    cam_data=bpy.data.cameras.new("北端外梯预览相机")
    cam=bpy.data.objects.new(cam_data.name,cam_data);s.collection.objects.link(cam)
    cam.location=(169,103,6.8)
    cam.rotation_euler=(Vector((163.5,76.2,2.9))-cam.location).to_track_quat("-Z","Y").to_euler()
    s.camera=cam;cam_data.lens=46;cam_data.clip_end=190
    s.render.engine="CYCLES";s.cycles.samples=64;s.cycles.use_denoising=False
    s.render.resolution_x=1150;s.render.resolution_y=690;s.render.resolution_percentage=100
    s.render.film_transparent=False;s.render.use_border=False
    s.render.image_settings.file_format="PNG"
    s.render.filepath=str(Path(output).resolve())
    bpy.ops.render.render(write_still=True)

if __name__=="__main__":
    render(sys.argv[sys.argv.index("--")+1])
