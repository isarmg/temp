"""Render from the saved whole-campus Blender file, no photo textures."""
import bpy,sys
from pathlib import Path
from mathutils import Vector
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent),str(HERE.parent.parent)]
from refine_gym_east_paving import check
args=sys.argv[sys.argv.index('--')+1:]
out=Path(args[0]).resolve();out.mkdir(parents=True,exist_ok=True)
s=next(s for s in bpy.data.scenes if s.name.startswith('主场景'))
print(check(s),flush=True)
cam=bpy.data.objects.new('临时相机 · 体育馆东侧',bpy.data.cameras.new('体育馆东侧'));s.collection.objects.link(cam);s.camera=cam
s.render.engine='CYCLES';s.cycles.samples=int(args[1]) if len(args)>1 else 24;s.cycles.use_denoising=False
s.render.resolution_x=1100;s.render.resolution_y=820;s.render.resolution_percentage=100;s.render.use_border=False;s.render.image_settings.file_format='PNG';cam.data.clip_end=600;cam.data.type='ORTHO'
for name,pos,look,scale in [('gym-east-oblique',(55,63,26),(28,79,2),47),('gym-east-plan',(29,79,90),(29,79,0),49)]:
    cam.location=pos;cam.rotation_euler=(Vector(look)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=scale
    s.render.filepath=str(out/(name+'.png'));bpy.ops.render.render(write_still=True)
