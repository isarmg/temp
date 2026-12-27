"""Render the saved real Blender scene; the same camera renders before/after."""
import bpy,sys
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_yaolan_sw_display import COL
out=Path(sys.argv[sys.argv.index("--")+1]).resolve()
out.mkdir(parents=True,exist_ok=True)
s=next(q for q in bpy.data.scenes if q.name.startswith("主场景"))
bpy.context.window.scene=s
c=bpy.data.collections[COL]
cam=bpy.data.objects.new("Temporary review camera",bpy.data.cameras.new("Temporary review camera"));s.collection.objects.link(cam);s.camera=cam
s.render.engine="CYCLES";s.cycles.samples=12;s.cycles.use_denoising=True;s.cycles.device="CPU"
s.render.resolution_x=1080;s.render.resolution_y=720;s.render.resolution_percentage=100
s.render.image_settings.file_format="PNG";s.render.film_transparent=False;s.render.use_stamp=False
def render(eye,aim,lens,name,on):
 c.hide_render=not on
 cam.location=eye
 cam.rotation_euler=(Vector(aim)-cam.location).to_track_quat("-Z","Y").to_euler()
 cam.data.lens=lens
 bpy.context.view_layer.update()
 s.render.filepath=str(out/name)
 bpy.ops.render.render(write_still=True,scene=s.name)
# Road-side comparison (same lens, eye, aim, geometry and atmosphere; only the
# new audited collection is hidden for the original appearance).
render((126.5,118.6,3.35),(113.15,108.8,2.55),36,"yaolan-sw-before.png",False)
render((126.5,118.6,3.35),(113.15,108.8,2.55),36,"yaolan-sw-after.png",True)
# Near point gives the cabinet, stone edge, open wood fence and paving detail.
render((119.1,114.1,3.1),(112.8,108.5,2.35),27,"yaolan-sw-near.png",True)
