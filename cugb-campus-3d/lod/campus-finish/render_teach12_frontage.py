"""Render actual frontage from the saved whole-campus scene, not source photos."""
import bpy
import sys
from pathlib import Path
from mathutils import Vector
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent),str(HERE.parent.parent)]
from refine_teach12_frontage import check
args=sys.argv[sys.argv.index('--')+1:]
output=Path(args[0]).resolve();output.mkdir(parents=True,exist_ok=True)
s=next(s for s in bpy.data.scenes if s.name.startswith('主场景'))
print(check(s),flush=True)
cam=bpy.data.objects.new('临时相机 · 教12北侧',bpy.data.cameras.new('教12北侧'));s.collection.objects.link(cam);s.camera=cam
s.render.engine='CYCLES';s.cycles.samples=int(args[1]) if len(args)>1 else 24;s.cycles.use_denoising=False
s.render.resolution_x=1100;s.render.resolution_y=820;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.use_border=False;cam.data.clip_end=600
for name,pos,look,scale in [('frontage-oblique',(249,280,12),(259,266,2),38),('frontage-plan',(259,266,85),(259,266,0),51)]:
    cam.data.type='ORTHO';cam.location=pos;cam.rotation_euler=(Vector(look)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=scale
    s.render.filepath=str(output/(name+'.png'));bpy.ops.render.render(write_still=True)
