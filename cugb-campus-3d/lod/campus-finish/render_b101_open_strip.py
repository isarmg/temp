"""Actual Blender stills of the corrected open strip; camera not saved."""
import bpy,sys,gzip,json
from pathlib import Path
from mathutils import Vector
HERE=Path(__file__).resolve().parent;sys.path[:0]=[str(HERE),str(HERE.parent),str(HERE.parent.parent)]
from b101_open_strip import check
args=sys.argv[sys.argv.index('--')+1:]
with gzip.open(args[0],'rt') as f:data=json.load(f)
output=Path(args[1]).resolve();output.mkdir(parents=True,exist_ok=True)
s=next(s for s in bpy.data.scenes if s.name.startswith('主场景'));bpy.context.window.scene=s
print(check(s,data),flush=True)
cam=bpy.data.objects.new('临时相机 · B101条带',bpy.data.cameras.new('B101条带'));s.collection.objects.link(cam);s.camera=cam
s.render.engine='CYCLES';s.cycles.samples=int(args[2]) if len(args)>2 else 48;s.cycles.use_denoising=False
s.render.resolution_x=1000;s.render.resolution_y=850;s.render.resolution_percentage=100;s.render.use_border=False;s.render.image_settings.file_format='PNG';cam.data.type='ORTHO';cam.data.clip_end=600
for name,pos,look,scale in [('b101-oblique',(553,230,65),(506,256,1),65),('b101-plan',(506,256,90),(506,256,0),52)]:
    cam.location=pos;cam.rotation_euler=(Vector(look)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=scale;s.render.filepath=str(output/(name+'.png'));bpy.ops.render.render(write_still=True)
