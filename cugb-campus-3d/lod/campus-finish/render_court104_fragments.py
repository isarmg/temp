import bpy,sys,os
a=sys.argv[sys.argv.index("--")+1:];out=__import__("pathlib").Path(a[0]);out.mkdir(parents=True,exist_ok=True)
from pathlib import Path
from mathutils import Vector
s=bpy.context.scene;assert len(s.objects)==(9241 if "学14凹庭104 · 实缝原砖与同砖合并展示" in s.objects else 9240)
before={o.name for o in s.objects}
for sc in list(bpy.data.scenes):
 if sc!=s:bpy.data.scenes.remove(sc)
bpy.data.orphans_purge(do_recursive=True);assert {o.name for o in s.objects}==before
cam=bpy.data.objects.new("学14凹庭同砖修正核证镜头",bpy.data.cameras.new("学14凹庭同砖修正核证镜头"));s.collection.objects.link(cam);s.camera=cam
s.render.engine="CYCLES";s.cycles.samples=int(os.environ.get("CUGB_RENDER_SAMPLES","16"));s.cycles.use_denoising=os.environ.get("CUGB_RENDER_DENOISE","0")=="1";s.cycles.use_light_tree=False;s.render.use_persistent_data=False
w=s.world.cycles
if hasattr(w,"sampling_method"):w.sampling_method="MANUAL"
if hasattr(w,"sample_map_resolution"):w.sample_map_resolution=256
s.render.resolution_x=1000;s.render.resolution_y=720;s.render.resolution_percentage=100;s.render.use_border=False;s.render.image_settings.file_format="PNG";cam.data.clip_end=600
# same old validated preview camera; angle not asserted to be panorama camera.
for name,pos,aim,mode,f in (("学14凹庭西口",(-3.5,198.,1.7),(9.0,197.5,.8),"PERSP",24),("学14凹庭北树座",(1.8,202.9,2.0),(5.,207.0,.9),"PERSP",25),("学14凹庭俯视",(8.5,196.8,66),(8.5,196.8,0.),"ORTHO",37)):
 if len(a)>1 and a[1]!=name:continue
 cam.location=pos;cam.rotation_euler=(Vector(aim)-cam.location).to_track_quat("-Z","Y").to_euler();cam.data.type=mode
 if mode=="ORTHO":cam.data.ortho_scale=f
 else:cam.data.lens=f
 s.render.filepath=str(out/(name+".png"));bpy.ops.render.render(write_still=True)
