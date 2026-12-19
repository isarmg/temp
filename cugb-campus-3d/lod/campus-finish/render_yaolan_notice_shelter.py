"""Read-back preview of actual editable shelter geometry and retained street."""
from pathlib import Path
import sys
import bpy
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_yaolan_notice_shelter import check_yaolan_notice_shelter

def render(output):
    s=next(s for s in bpy.data.scenes if s.name.startswith("主场景"))
    bpy.context.window.scene=s
    print(check_yaolan_notice_shelter(s),flush=True)
    keep=tuple(("摇篮路口 · ","摇篮路 · ","中北路","东侧 · ","西侧 · ",
                "OSM 校园地表","政楼 · ","摇篮路东段"))
    for o in s.objects:
        if not o.name.startswith(keep) and not o.name.startswith("B018"):
            o.hide_render=True
    lamp=bpy.data.lights.new("局部日光","SUN")
    lamp.energy=2.;lamp.angle=.22
    o=bpy.data.objects.new("局部日光",lamp);s.collection.objects.link(o)
    o.rotation_euler=Vector((.30,.76,-.76)).to_track_quat("-Z","Y").to_euler()
    w=bpy.data.worlds.new("路口预览环境")
    w.use_nodes=True;s.world=w
    w.node_tree.nodes["Background"].inputs[0].default_value=(.54,.68,.86,1)
    w.node_tree.nodes["Background"].inputs[1].default_value=.57
    cam=bpy.data.objects.new("路口宣传栏预览",bpy.data.cameras.new("路口宣传栏预览"))
    s.collection.objects.link(cam);s.camera=cam
    cam.location=(135,116,6.1)
    cam.rotation_euler=(Vector((149.2,131.6,1.12))-cam.location).to_track_quat("-Z","Y").to_euler()
    cam.data.lens=36
    cam.data.clip_end=275
    s.render.engine="CYCLES";s.cycles.samples=18;s.cycles.use_denoising=False
    s.render.resolution_x=1050;s.render.resolution_y=635;s.render.resolution_percentage=100
    s.render.use_border=False;s.render.image_settings.file_format="PNG"
    s.render.filepath=str(Path(output).resolve())
    bpy.ops.render.render(write_still=True)

if __name__=="__main__":
    render(sys.argv[sys.argv.index("--")+1])
