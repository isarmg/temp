"""Exact saved Blender geometry with matching before-after cameras."""
import bpy,sys
from pathlib import Path
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:];out=Path(a[0]);out.mkdir(parents=True,exist_ok=True)
s=bpy.context.scene;c=bpy.data.objects.new("夏日广场南阶实际镜头",bpy.data.cameras.new("夏日广场南阶实际镜头"));s.collection.objects.link(c);s.camera=c
s.render.engine="CYCLES";s.cycles.samples=int(a[1])if len(a)>1 else 24;s.cycles.use_denoising=False;s.render.resolution_x=1200;s.render.resolution_y=850;s.render.resolution_percentage=100;s.render.use_border=False;s.render.image_settings.file_format="PNG";c.data.clip_end=600
for name,pos,aim,kind,f in (("夏日广场南阶-南向北整体",(-25.65,157.8,2.45),(-25.4,166.4,1.8),"PERSP",16),("夏日广场南阶-西南转角望东",(-44.5,159.0,2.3),(-14.7,165.8,2.6),"PERSP",24),("夏日广场南阶-东南花床与石阶",(-25.75,158.2,2.15),(-14.5,165.4,1.75),"PERSP",23),("夏日广场南阶-斜俯视",(-23.8,165.5,68),(-23.8,165.5,0.),"ORTHO",45)):
 if len(a)>2 and a[2]!=name:continue
 c.location=pos;c.rotation_euler=(Vector(aim)-c.location).to_track_quat("-Z","Y").to_euler();c.data.type=kind
 if kind=="ORTHO":c.data.ortho_scale=f
 else:c.data.lens=f
 s.render.filepath=str(out/(name+".png"));bpy.ops.render.render(write_still=True)
