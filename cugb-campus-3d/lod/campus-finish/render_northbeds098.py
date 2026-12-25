"""Render three actual views of the verified local planter addition."""
import bpy,sys
from pathlib import Path
from mathutils import Vector
a=sys.argv[sys.argv.index("--")+1:];out=Path(a[0]);out.mkdir(parents=True,exist_ok=True)
s=bpy.context.scene;c=bpy.data.objects.new("夏广东北石池098真实观察镜头",bpy.data.cameras.new("夏广东北石池098真实观察镜头"))
s.collection.objects.link(c);s.camera=c;s.render.engine="CYCLES";s.cycles.samples=int(a[1])if len(a)>1 else 32;s.cycles.use_denoising=False
s.render.resolution_x=1200;s.render.resolution_y=850;s.render.resolution_percentage=100;s.render.use_border=False
s.render.image_settings.file_format="PNG";c.data.clip_end=600
for name,pos,aim,kind,f in (
 ("北阶花池098-街侧完整两池和入口",(-15.4,234.9,2.50),(-15.0,225.5,.92),"PERSP",22),
 ("北阶花池098-广场内反向",(-15.45,215.6,2.32),(-15.2,226.7,1.0),"PERSP",22),
 ("北阶花池098-俯视接道路幅",(-14.5,228,30),(-14.5,228,0.),"ORTHO",23)):
    if len(a)>2 and a[2]!=name:continue
    c.location=pos;c.rotation_euler=(Vector(aim)-c.location).to_track_quat("-Z","Y").to_euler();c.data.type=kind
    if kind=="ORTHO":c.data.ortho_scale=f
    else:c.data.lens=f
    s.render.filepath=str(out/(name+".png"));bpy.ops.render.render(write_still=True)
