"""Render the full-width real B095 canopy from a reopened integrated model."""
import bpy,gzip,json,sys
from pathlib import Path
from mathutils import Vector
lod=Path(__file__).resolve().parent.parent;project=lod.parent
sys.path[:0]=[str(project),str(lod),str(lod/'campus-finish')]
from check_grandstand import check_grandstand
from check_grandstand_north_stair import check_grandstand_north_stair
from refine_grandstand_north_wall import check_grandstand_north_wall
from refine_scope_correction import verify_scope
from refine_grandstand import CODE,KEY,stand_axis
from refine_teaching_1 import Front
s=next(s for s in bpy.data.scenes if s.name.startswith('主场景'));bpy.context.window.scene=s
data=json.load(gzip.open(lod/'conference-east'/'scope-layers.json.gz','rt'))
print('readback',len(s.objects),len(bpy.data.scenes),verify_scope(s),check_grandstand(s,data,scoped=True),check_grandstand_north_stair(s,data),check_grandstand_north_wall(s,data),flush=True)
e=stand_axis(next(r for r in data['buildings'] if r['key']==KEY)['polygon'][0],Front)
# Full front, not a cropped detail. Real scene, no isolated fake objects.
camd=bpy.data.cameras.new('全幅棚面验收');cam=bpy.data.objects.new(camd.name,camd);s.collection.objects.link(cam)
cam.location=e.p(e.w/2,95,8);t=e.p(e.w/2,-4,5.4);cam.rotation_euler=(t-cam.location).to_track_quat('-Z','Y').to_euler();s.camera=cam
camd.type='ORTHO';camd.ortho_scale=e.w+17;camd.clip_end=250
s.render.engine='CYCLES';s.cycles.samples=48;s.cycles.use_denoising=False
s.render.resolution_x=1800;s.render.resolution_y=650;s.render.resolution_percentage=100;s.render.film_transparent=False;s.render.image_settings.file_format='PNG'
s.render.filepath=str(Path(sys.argv[sys.argv.index('--')+1]).resolve());bpy.ops.render.render(write_still=True)
