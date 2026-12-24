"""Actual saved Blender scene; same cameras for before/after, no edits saved."""
import bpy,sys,math
from mathutils import Vector
from pathlib import Path
a=sys.argv[sys.argv.index('--')+1:];out=Path(a[0]);out.mkdir(parents=True,exist_ok=True)
s=bpy.context.scene;cam=bpy.data.objects.new('学14支道104前后实景镜头',bpy.data.cameras.new('学14支道104前后实景镜头'));s.collection.objects.link(cam);s.camera=cam;s.render.engine='CYCLES';s.cycles.samples=int(a[1]) if len(a)>1 else 24;s.cycles.use_denoising=False
s.render.resolution_x=1200;s.render.resolution_y=850;s.render.resolution_percentage=100;s.render.use_border=False;s.render.image_settings.file_format='PNG';cam.data.clip_end=600
for name,pos,aim,mode,val in [('学14西侧-北口向南',(-3.34,237.7,1.72),(-3.2,218.,.65),'PERSP',22),('夏日广场东侧-104向北',(-2.4,201.,1.72),(-3.9,221.,.75),'PERSP',22),('学14西侧-南北石道俯视',(-2.7,200.,95),(-2.7,200.,0.),'ORTHO',108)]:
 if len(a)>2 and a[2]!=name:continue
 cam.location=pos;cam.rotation_euler=(Vector(aim)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type=mode
 if mode=='ORTHO':cam.data.ortho_scale=val
 else:cam.data.lens=val
 s.render.filepath=str(out/(name+'.png'));bpy.ops.render.render(write_still=True)
