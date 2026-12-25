import bpy,sys
a=sys.argv[sys.argv.index("--")+1:];out=__import__("pathlib").Path(a[0]);out.mkdir(parents=True,exist_ok=True)
from pathlib import Path
from mathutils import Vector
s=bpy.context.scene;assert len(s.objects)==(9240 if "学14西侧104 · 连续灰石稳定段" in s.objects else 9238)
before={o.name for o in s.objects}
for sc in list(bpy.data.scenes):
 if sc!=s:bpy.data.scenes.remove(sc)
bpy.data.orphans_purge(do_recursive=True);assert {o.name for o in s.objects}==before
cam=bpy.data.objects.new("学14支道连续铺面核证镜头",bpy.data.cameras.new("学14支道连续铺面核证镜头"));s.collection.objects.link(cam);s.camera=cam
s.render.engine="CYCLES";s.cycles.samples=16;s.cycles.use_denoising=False;s.cycles.use_light_tree=False;s.render.use_persistent_data=False
w=s.world.cycles
if hasattr(w,"sampling_method"):w.sampling_method="MANUAL"
if hasattr(w,"sample_map_resolution"):w.sample_map_resolution=256
s.render.resolution_x=1000;s.render.resolution_y=720;s.render.resolution_percentage=100;s.render.use_border=False;s.render.image_settings.file_format="PNG";cam.data.clip_end=600
# same old validated preview camera; angle not asserted to be panorama camera.
for name,pos,aim,mode,f in (("学14北口向南",(-3.34,237.7,1.72),(-3.2,218.,.65),"PERSP",22),("夏广东侧104向北",(-2.4,201.,1.72),(-3.9,221.,.75),"PERSP",22),("学14石道俯视",(-2.7,200.,95),(-2.7,200.,0.),"ORTHO",108)):
 if len(a)>1 and a[1]!=name:continue
 cam.location=pos;cam.rotation_euler=(Vector(aim)-cam.location).to_track_quat("-Z","Y").to_euler();cam.data.type=mode
 if mode=="ORTHO":cam.data.ortho_scale=f
 else:cam.data.lens=f
 s.render.filepath=str(out/(name+".png"));bpy.ops.render.render(write_still=True)
