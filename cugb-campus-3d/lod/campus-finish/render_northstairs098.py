"""Render actual saved Blender scene with unchanged view choices."""
import bpy,sys
from pathlib import Path
from mathutils import Vector
args=sys.argv[sys.argv.index("--")+1:];out=Path(args[0]);out.mkdir(parents=True,exist_ok=True)
s=bpy.context.scene;c=bpy.data.objects.new("夏广北阶098真实观察镜头",bpy.data.cameras.new("夏广北阶098真实观察镜头"))
s.collection.objects.link(c);s.camera=c
s.render.engine="CYCLES";s.cycles.samples=int(args[1])if len(args)>1 else 24;s.cycles.use_denoising=False
s.render.resolution_x=1200;s.render.resolution_y=850;s.render.resolution_percentage=100;s.render.use_border=False
s.render.image_settings.file_format="PNG";c.data.clip_end=600
for name,pos,aim,kind,f in (
 ("北阶098-街侧三级实体",(-15.5,232.2,2.25),(-15.6,225.5,.65),"PERSP",28),
 ("北阶098-东北斜视接道",(-9.5,232.3,3.15),(-15.6,226.2,.52),"PERSP",30),
 ("北阶098-入口俯视",(-15.5,228.4,31),(-15.5,228.4,0.),"ORTHO",22)):
    if len(args)>2 and args[2]!=name:continue
    c.location=pos;c.rotation_euler=(Vector(aim)-c.location).to_track_quat("-Z","Y").to_euler();c.data.type=kind
    if kind=="ORTHO":c.data.ortho_scale=f
    else:c.data.lens=f
    s.render.filepath=str(out/(name+".png"));bpy.ops.render.render(write_still=True)
