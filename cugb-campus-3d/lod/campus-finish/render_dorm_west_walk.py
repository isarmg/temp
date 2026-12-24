"""Render only the actual stored Blender scene with two new cameras; no scene changes saved."""
import bpy,sys
from pathlib import Path
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:];out=Path(args[0]);out.mkdir(parents=True,exist_ok=True)
s=bpy.context.scene;cam=bpy.data.objects.new('本轮学9学15实际预览',bpy.data.cameras.new('本轮预览镜头'));s.collection.objects.link(cam);s.camera=cam
s.render.engine='CYCLES';s.cycles.samples=int(args[1]) if len(args)>1 else 20;s.cycles.use_denoising=False
s.render.resolution_x=1200;s.render.resolution_y=850;s.render.resolution_percentage=100;s.render.use_border=False;s.render.image_settings.file_format='PNG';cam.data.clip_end=600
for name,pos,look,mode,val in [('学9学15西侧通道-人行视角',(40.7,155.5,1.65),(40.1,178,1.2),'PERSP',24),('学9学15西侧通道-俯视',(40.2,162.15,105),(40.2,162.15,0),'ORTHO',112)]:
    if len(args)>2 and args[2]!=name:continue
    cam.location=pos;cam.rotation_euler=(Vector(look)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type=mode
    if mode=='ORTHO':cam.data.ortho_scale=val
    else:cam.data.lens=val
    s.render.filepath=str(out/(name+'.png'));bpy.ops.render.render(write_still=True)
