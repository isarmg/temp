"""Reproducible real Blender stills with new collection disabled/enabled."""
import bpy,sys
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_westfield_north_flower import COL
out=Path(sys.argv[sys.argv.index("--")+1]).resolve()
out.mkdir(parents=True,exist_ok=True)
s=next(q for q in bpy.data.scenes if q.name.startswith("主场景"))
bpy.context.window.scene=s;c=bpy.data.collections[COL]
cam=bpy.data.objects.new("Temporary review camera",bpy.data.cameras.new("Temporary review camera"))
s.collection.objects.link(cam);s.camera=cam
s.render.engine="CYCLES";s.cycles.samples=12;s.cycles.use_denoising=True;s.cycles.device="CPU"
s.render.resolution_x=1080;s.render.resolution_y=720;s.render.resolution_percentage=100
s.render.image_settings.file_format="PNG";s.render.film_transparent=False;s.render.use_stamp=False
def render(eye,aim,lens,name,on):
 c.hide_render=not on
 cam.location=eye;cam.rotation_euler=(Vector(aim)-cam.location).to_track_quat("-Z","Y").to_euler()
 cam.data.lens=lens;bpy.context.view_layer.update()
 s.render.filepath=str(out/name)
 bpy.ops.render.render(write_still=True,scene=s.name)
render((130.4,118.8,3.10),(149,96.0,1.5),33,"westfield-north-before.png",False)
render((130.4,118.8,3.10),(149,96.0,1.5),33,"westfield-north-after.png",True)
render((136.0,96.2,2.6),(150.9,96.0,1.05),35,"westfield-north-near.png",True)
