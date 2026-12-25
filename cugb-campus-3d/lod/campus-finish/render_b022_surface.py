import bpy,sys
a=sys.argv[sys.argv.index("--")+1:];out=__import__("pathlib").Path(a[0]);out.mkdir(parents=True,exist_ok=True)
from pathlib import Path
from mathutils import Vector
s=bpy.context.scene;assert len(s.objects)==9237
before={o.name for o in s.objects}
for sc in list(bpy.data.scenes):
 if sc!=s:bpy.data.scenes.remove(sc)
bpy.data.orphans_purge(do_recursive=True);assert {o.name for o in s.objects}==before
cam=bpy.data.objects.new("B022连续铺面核证镜头",bpy.data.cameras.new("B022连续铺面核证镜头"));s.collection.objects.link(cam);s.camera=cam
s.render.engine="CYCLES";s.cycles.samples=16;s.cycles.use_denoising=False;s.cycles.use_light_tree=False;s.render.use_persistent_data=False
w=s.world.cycles
if hasattr(w,"sampling_method"):w.sampling_method="MANUAL"
if hasattr(w,"sample_map_resolution"):w.sample_map_resolution=256
s.render.resolution_x=1000;s.render.resolution_y=720;s.render.resolution_percentage=100;s.render.use_border=False;s.render.image_settings.file_format="PNG";cam.data.clip_end=600
# same old validated preview camera; angle not asserted to be panorama camera.
for name,pos,aim,mode,f in (("B022东南广场连续面东侧", (43.7,260.5,1.70),(29.3,262.5,1.52),"PERSP",24),("B022东南广场连续面南侧",(26.0,236.7,1.68),(24.5,249.0,1.52),"PERSP",23),("B022东南广场连续面俯视",(29.5,252.0,105),(29.5,252.0,0),"ORTHO",78)):
 cam.location=pos;cam.rotation_euler=(Vector(aim)-cam.location).to_track_quat("-Z","Y").to_euler();cam.data.type=mode
 if mode=="ORTHO":cam.data.ortho_scale=f
 else:cam.data.lens=f
 s.render.filepath=str(out/(name+".png"));bpy.ops.render.render(write_still=True)
