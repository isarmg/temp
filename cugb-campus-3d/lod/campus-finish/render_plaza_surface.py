"""Actual static three-view checks of the continuous corrected paving."""
import bpy,sys
from pathlib import Path
from mathutils import Vector
a=sys.argv[sys.argv.index("--")+1:];out=Path(a[0]);out.mkdir(parents=True,exist_ok=True)
s=bpy.context.scene;cam=bpy.data.objects.new("夏广铺面核验镜头",bpy.data.cameras.new("夏广铺面核验镜头"));s.collection.objects.link(cam);s.camera=cam
s.render.engine="CYCLES";s.cycles.samples=int(a[1])if len(a)>1 else 32;s.cycles.use_denoising=False
s.render.resolution_x=1200;s.render.resolution_y=850;s.render.resolution_percentage=100;s.render.use_border=False;s.render.image_settings.file_format="PNG";cam.data.clip_end=600
for name,pos,aim,kind,f in (
("夏广连续铺面-广场内近景",(-15.45,215.6,2.32),(-15.2,226.7,1.0),"PERSP",22),
("夏广连续铺面-北阶接步",(-15.4,234.9,2.50),(-15.0,225.5,.92),"PERSP",22),
("夏广连续铺面-俯视",(-14.5,228,30),(-14.5,228,0.),"ORTHO",23)):
    cam.location=pos;cam.rotation_euler=(Vector(aim)-cam.location).to_track_quat("-Z","Y").to_euler();cam.data.type=kind
    if kind=="ORTHO":cam.data.ortho_scale=f
    else:cam.data.lens=f
    s.render.filepath=str(out/(name+".png"));bpy.ops.render.render(write_still=True)
