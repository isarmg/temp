"""Real Blender preview or formal release shot; no file save/model edits."""
import bpy,sys,os
from pathlib import Path
from mathutils import Vector
a=sys.argv[sys.argv.index("--")+1:];out=Path(a[0]);out.mkdir(parents=True,exist_ok=True)
s=bpy.context.scene;assert len(s.objects)==9246
before={o.name for o in s.objects}
for sc in list(bpy.data.scenes):
 if sc!=s:bpy.data.scenes.remove(sc)
bpy.data.orphans_purge(do_recursive=True);assert {o.name for o in s.objects}==before
cam=bpy.data.objects.new("夏广西缘106实景对位核证镜头",bpy.data.cameras.new("夏广西缘106实景对位核证镜头"));s.collection.objects.link(cam);s.camera=cam
s.render.engine="CYCLES";s.cycles.samples=int(os.environ.get("CUGB_RENDER_SAMPLES","16"));s.cycles.use_denoising=os.environ.get("CUGB_RENDER_DENOISE","0")=="1";s.cycles.use_light_tree=False;s.render.use_persistent_data=False
w=s.world.cycles
if hasattr(w,"sampling_method"):w.sampling_method="MANUAL"
if hasattr(w,"sample_map_resolution"):w.sample_map_resolution=256
s.render.resolution_x=1000;s.render.resolution_y=720;s.render.resolution_percentage=100;s.render.use_border=False;s.render.image_settings.file_format="PNG";cam.data.clip_end=600
for name,pos,aim,mode,f in (("西南角暖石挡墙与圆转步带",(-46.1,160.5,1.8),(-42.3,170.,.9),"PERSP",24),("西缘连续步带与旧道路",(-48.4,171.5,2.0),(-43.4,180.,.95),"PERSP",24),("西南石墙与步带俯视",(-44.7,176.5,54),(-44.7,176.5,0.),"ORTHO",42)):
 if len(a)>1 and a[1]!=name:continue
 cam.location=pos;cam.rotation_euler=(Vector(aim)-cam.location).to_track_quat("-Z","Y").to_euler();cam.data.type=mode
 if mode=="ORTHO":cam.data.ortho_scale=f
 else:cam.data.lens=f
 s.render.filepath=str(out/(name+".png"));bpy.ops.render.render(write_still=True)
