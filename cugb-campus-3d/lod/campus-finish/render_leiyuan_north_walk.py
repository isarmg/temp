"""Independent renders of the current model, not a generated scene."""
import bpy,sys
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from leiyuan_north_walk import check
s=next(s for s in bpy.data.scenes if s.name.startswith("主场景"));bpy.context.window.scene=s
print(check(s),flush=True)
camera=bpy.data.objects.new("临时相机 · 磊园北口",bpy.data.cameras.new("磊园北口"));s.collection.objects.link(camera);s.camera=camera
s.render.engine="CYCLES";s.cycles.samples=48;s.cycles.use_denoising=False
s.render.resolution_x=1200;s.render.resolution_y=850;s.render.resolution_percentage=100;s.render.use_border=False;s.render.image_settings.file_format="PNG"
out=Path(sys.argv[sys.argv.index("--")+1]);out.mkdir(parents=True,exist_ok=True)
for name,pos,look,scale in (("north-entry",(42.5,119.3,12.5),(35,105.5,0),22),("north-plan",(35.3,105,64),(35.3,105,0),23)):
    camera.location=pos;camera.rotation_euler=(Vector(look)-camera.location).to_track_quat("-Z","Y").to_euler()
    camera.data.type="ORTHO";camera.data.ortho_scale=scale;camera.data.clip_end=600
    s.render.filepath=str(out/(name+".png"));bpy.ops.render.render(write_still=True)
