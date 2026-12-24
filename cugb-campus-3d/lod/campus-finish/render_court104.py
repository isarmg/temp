"""Render the original exterior scene and actual saved courtyard before/after."""
import bpy,sys
from pathlib import Path
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:];out=Path(a[0]);out.mkdir(parents=True,exist_ok=True)
s=bpy.context.scene;c=bpy.data.objects.new("学14凹庭真实镜头",bpy.data.cameras.new("学14凹庭真实镜头"));s.collection.objects.link(c);s.camera=c
s.render.engine="CYCLES";s.cycles.samples=int(a[1])if len(a)>1 else 24;s.cycles.use_denoising=False;s.render.resolution_x=1200;s.render.resolution_y=850;s.render.resolution_percentage=100;s.render.use_border=False;s.render.image_settings.file_format="PNG";c.data.clip_end=600
for name,pos,aim,kind,f in (("学14西凹庭-入口全景",(-9.0,199.3,2.55),(11.0,199.0,2.0),"PERSP",19),("学14西凹庭-环树木座椅",(-3.5,202.0,2.15),(3.5,207.0,1.45),"PERSP",28),("学14西凹庭-砖铺与树座俯视",(9.,197.0,65.),(9.,197.,0.),"ORTHO",42)):
 if len(a)>2 and a[2]!=name:continue
 c.location=pos;c.rotation_euler=(Vector(aim)-c.location).to_track_quat("-Z","Y").to_euler();c.data.type=kind
 if kind=="ORTHO":c.data.ortho_scale=f
 else:c.data.lens=f
 s.render.filepath=str(out/(name+".png"));bpy.ops.render.render(write_still=True)
