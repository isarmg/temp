"""Actual Blender camera renders of local confirmed lawn, no saves."""
import bpy,sys,os
from pathlib import Path
from mathutils import Vector
a=sys.argv[sys.argv.index("--")+1:];out=Path(a[0]);out.mkdir(parents=True,exist_ok=True)
s=bpy.context.scene;assert len(s.objects)==9251
before={o.name for o in s.objects}
for sc in list(bpy.data.scenes):
 if sc!=s:bpy.data.scenes.remove(sc)
bpy.data.orphans_purge(do_recursive=True);assert {o.name for o in s.objects}==before
cam=bpy.data.objects.new("学10西路107场景核证相机",bpy.data.cameras.new("学10西路107场景核证相机"));s.collection.objects.link(cam);s.camera=cam
s.render.engine="CYCLES";s.cycles.samples=int(os.environ.get("CUGB_RENDER_SAMPLES","16"));s.cycles.use_denoising=False;s.cycles.use_light_tree=False;s.render.use_persistent_data=False
w=s.world.cycles
if hasattr(w,"sampling_method"):w.sampling_method="MANUAL"
if hasattr(w,"sample_map_resolution"):w.sample_map_resolution=256
s.render.resolution_x=1000;s.render.resolution_y=720;s.render.resolution_percentage=100;s.render.use_border=False;s.render.image_settings.file_format="PNG";cam.data.clip_end=600
for name,pos,aim,mode,f in (("学10西路朝南低木栅与绿带",(-98.8,151.8,1.7),(-106.,142.,1.1),"PERSP",25),("学10西路反向草地与原街",(-97.8,130.8,1.9),(-105.3,141.,1.05),"PERSP",25),("会议中心东侧绿带实景范围俯视",(-103.1,142.,45),(-103.1,142.,0),"ORTHO",30)):
 if len(a)>1 and a[1]!=name:continue
 cam.location=pos;cam.rotation_euler=(Vector(aim)-cam.location).to_track_quat("-Z","Y").to_euler();cam.data.type=mode
 if mode=="ORTHO":cam.data.ortho_scale=f
 else:cam.data.lens=f
 s.render.filepath=str(out/(name+".png"));bpy.ops.render.render(write_still=True)
