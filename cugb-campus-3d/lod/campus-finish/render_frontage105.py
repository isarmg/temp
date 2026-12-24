"""Render saved real Blender scene, exact same cameras before and after."""
import bpy,sys
from pathlib import Path
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:];out=Path(a[0]);out.mkdir(parents=True,exist_ok=True)
s=bpy.context.scene;c=bpy.data.objects.new("夏日广场南缘105实际镜头",bpy.data.cameras.new("夏日广场南缘105实际镜头"));s.collection.objects.link(c);s.camera=c
s.render.engine="CYCLES";s.cycles.samples=int(a[1])if len(a)>1 else 24;s.cycles.use_denoising=False;s.render.resolution_x=1200;s.render.resolution_y=850;s.render.resolution_percentage=100;s.render.use_border=False;s.render.image_settings.file_format="PNG";c.data.clip_end=600
for name,pos,aim,kind,f in (("夏日广场南缘-学10北侧向东",(-43.4,159.7,1.95),(-7.0,160.8,1.1),"PERSP",22),("夏日广场南缘-石道及原南阶",(-25.65,157.8,2.15),(-25.4,166.4,1.1),"PERSP",23),("夏日广场南缘-完整接道俯视",(-24.0,160.75,75.),(-24.,160.75,0.),"ORTHO",59)):
 if len(a)>2 and a[2]!=name:continue
 c.location=pos;c.rotation_euler=(Vector(aim)-c.location).to_track_quat("-Z","Y").to_euler();c.data.type=kind
 if kind=="ORTHO":c.data.ortho_scale=f
 else:c.data.lens=f
 s.render.filepath=str(out/(name+".png"));bpy.ops.render.render(write_still=True)
