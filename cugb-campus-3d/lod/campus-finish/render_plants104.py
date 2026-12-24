"""Actual saved Blender scene; same cameras for before/after, no edits saved."""
import bpy,sys,math
from mathutils import Vector
from pathlib import Path
a=sys.argv[sys.argv.index('--')+1:];out=Path(a[0]);out.mkdir(parents=True,exist_ok=True)
s=bpy.context.scene;cam=bpy.data.objects.new('夏日广场104花池前后实景镜头',bpy.data.cameras.new('夏日广场104花池前后实景镜头'));s.collection.objects.link(cam);s.camera=cam;s.render.engine='CYCLES';s.cycles.samples=int(a[1]) if len(a)>1 else 24;s.cycles.use_denoising=False
s.render.resolution_x=1200;s.render.resolution_y=850;s.render.resolution_percentage=100;s.render.use_border=False;s.render.image_settings.file_format='PNG';cam.data.clip_end=600
for name,pos,aim,mode,val in [('夏日广场东阶-两侧花池与行道绿化',(3.0,198.6,2.35),(-8.,198.5,1.1),'PERSP',20),('夏日广场东阶-南花池红月季',(-2.2,204.7,2.2),(-8.0,192.1,1.0),'PERSP',23),('夏日广场东阶-双池与阶梯俯视',(-7.1,198.6,75),(-7.1,198.6,0.),'ORTHO',42)]:
 if len(a)>2 and a[2]!=name:continue
 cam.location=pos;cam.rotation_euler=(Vector(aim)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type=mode
 if mode=='ORTHO':cam.data.ortho_scale=val
 else:cam.data.lens=val
 s.render.filepath=str(out/(name+'.png'));bpy.ops.render.render(write_still=True)
