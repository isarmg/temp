import bpy,sys
a=sys.argv[sys.argv.index("--")+1:];out=__import__("pathlib").Path(a[0]);out.mkdir(parents=True,exist_ok=True)
from pathlib import Path
from mathutils import Vector
s=bpy.context.scene;assert len(s.objects)==(9238 if "北马路098 · 连续石铺面" in s.objects else 9237)
before={o.name for o in s.objects}
for sc in list(bpy.data.scenes):
 if sc!=s:bpy.data.scenes.remove(sc)
bpy.data.orphans_purge(do_recursive=True);assert {o.name for o in s.objects}==before
cam=bpy.data.objects.new("北马路连续铺面核证镜头",bpy.data.cameras.new("北马路连续铺面核证镜头"));s.collection.objects.link(cam);s.camera=cam
s.render.engine="CYCLES";s.cycles.samples=16;s.cycles.use_denoising=False;s.cycles.use_light_tree=False;s.render.use_persistent_data=False
w=s.world.cycles
if hasattr(w,"sampling_method"):w.sampling_method="MANUAL"
if hasattr(w,"sample_map_resolution"):w.sample_map_resolution=256
s.render.resolution_x=1000;s.render.resolution_y=720;s.render.resolution_percentage=100;s.render.use_border=False;s.render.image_settings.file_format="PNG";cam.data.clip_end=600
# same old validated preview camera; angle not asserted to be panorama camera.
for name,pos,aim,mode,f in (("北马路连续铺面向西",(-3.4,238.2,1.65),(-31,239.0,.7),"PERSP",22),("北马路连续铺面向东",(-16.,238.7,2.4),(13.7,240.,.7),"PERSP",24),("北马路连续铺面俯视",(-6.,238.,82),(-6.,238.,0.),"ORTHO",48)):
 if len(a)>1 and a[1]!=name:continue
 cam.location=pos;cam.rotation_euler=(Vector(aim)-cam.location).to_track_quat("-Z","Y").to_euler();cam.data.type=mode
 if mode=="ORTHO":cam.data.ortho_scale=f
 else:cam.data.lens=f
 s.render.filepath=str(out/(name+".png"));bpy.ops.render.render(write_still=True)
