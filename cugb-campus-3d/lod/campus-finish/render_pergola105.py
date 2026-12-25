"""Render three actual views of the two corrected south pergola segments."""
import bpy,sys
from pathlib import Path
from mathutils import Vector
args=sys.argv[sys.argv.index("--")+1:]
out=Path(args[0]);out.mkdir(parents=True,exist_ok=True)
s=bpy.context.scene;c=bpy.data.objects.new("夏广南廊105实际观察镜头",bpy.data.cameras.new("夏广南廊105实际观察镜头"))
s.collection.objects.link(c);s.camera=c
s.render.engine="CYCLES";s.cycles.samples=int(args[1])if len(args)>1 else 24;s.cycles.use_denoising=False
s.render.resolution_x=1200;s.render.resolution_y=850;s.render.resolution_percentage=100;s.render.use_border=False
s.render.image_settings.file_format="PNG";c.data.clip_end=600
for name,pos,aim,kind,f in (
 ("南廊105-南阶中央通道",(-25.65,157.8,2.45),(-25.4,166.4,1.8),"PERSP",16),
 ("南廊105-广场内望南",(-25.65,188.3,2.28),(-25.45,167.6,2.29),"PERSP",22),
 ("南廊105-俯视全高开口",(-23.8,165.5,68),(-23.8,165.5,0.),"ORTHO",45)):
    if len(args)>2 and args[2]!=name:continue
    c.location=pos;c.rotation_euler=(Vector(aim)-c.location).to_track_quat("-Z","Y").to_euler();c.data.type=kind
    if kind=="ORTHO":c.data.ortho_scale=f
    else:c.data.lens=f
    s.render.filepath=str(out/(name+".png"));bpy.ops.render.render(write_still=True)
