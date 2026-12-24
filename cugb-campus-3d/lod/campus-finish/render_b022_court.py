"""Actual saved scene, no changes to source model."""
import bpy,sys
from pathlib import Path
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:];out=Path(args[0]);out.mkdir(parents=True,exist_ok=True)
s=bpy.context.scene;cam=bpy.data.objects.new('B022实际预览镜头',bpy.data.cameras.new('B022实际预览镜头'));s.collection.objects.link(cam);s.camera=cam
s.render.engine='CYCLES';s.cycles.samples=int(args[1]) if len(args)>1 else 28;s.cycles.use_denoising=False;s.render.resolution_x=1200;s.render.resolution_y=850;s.render.resolution_percentage=100;s.render.use_border=False;s.render.image_settings.file_format='PNG';cam.data.clip_end=600
for name,pos,look,mode,val in [('教工餐厅-南广场人行',(26.0,236.7,1.68),(24.5,249.0,1.52),'PERSP',23),('教工餐厅-东广场人行',(43.7,260.5,1.70),(29.3,262.5,1.52),'PERSP',24),('教工餐厅-东南广场俯视',(29.5,252.0,105),(29.5,252.0,0),'ORTHO',78)]:
 if len(args)>2 and args[2]!=name:continue
 cam.location=pos;cam.rotation_euler=(Vector(look)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type=mode
 if mode=='ORTHO':cam.data.ortho_scale=val
 else:cam.data.lens=val
 s.render.filepath=str(out/(name+'.png'));bpy.ops.render.render(write_still=True)
