"""Actual saved Blender scene; same cameras for before/after, no edits saved."""
import bpy,sys,math
from mathutils import Vector
from pathlib import Path
a=sys.argv[sys.argv.index('--')+1:];out=Path(a[0]);out.mkdir(parents=True,exist_ok=True)
s=bpy.context.scene;cam=bpy.data.objects.new('098北马路前后实景预览镜头',bpy.data.cameras.new('098北马路前后实景预览镜头'));s.collection.objects.link(cam);s.camera=cam;s.render.engine='CYCLES';s.cycles.samples=int(a[1]) if len(a)>1 else 24;s.cycles.use_denoising=False
s.render.resolution_x=1200;s.render.resolution_y=850;s.render.resolution_percentage=100;s.render.use_border=False;s.render.image_settings.file_format='PNG';cam.data.clip_end=600
for name,pos,aim,mode,val in [('北马路-向西接餐饮中心',(-3.4,238.2,1.65),(-31,239.0,.7),'PERSP',22),('北马路-向东接教工餐厅',(-16.,238.7,2.4),(13.7,240.,.7),'PERSP',24),('北马路-石板接缝俯视',(-6.,238.,82),(-6.,238.,0.),'ORTHO',48)]:
 if len(a)>2 and a[2]!=name:continue
 cam.location=pos;cam.rotation_euler=(Vector(aim)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type=mode
 if mode=='ORTHO':cam.data.ortho_scale=val
 else:cam.data.lens=val
 s.render.filepath=str(out/(name+'.png'));bpy.ops.render.render(write_still=True)
