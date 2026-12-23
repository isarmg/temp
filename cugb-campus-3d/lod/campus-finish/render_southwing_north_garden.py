"""Actual Blender stills; no image synthesis or external photographs."""
import sys,bpy
from pathlib import Path
from mathutils import Vector
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent),str(HERE.parent.parent)]
from southwing_north_garden import check
def render(out,samples=48):
    s=next(s for s in bpy.data.scenes if s.name.startswith("主场景"))
    bpy.context.window.scene=s
    print("NORTH GARDEN",check(s),flush=True)
    cam=bpy.data.objects.new("临时相机 · 南翼楼北侧",bpy.data.cameras.new("南翼楼北侧"))
    s.collection.objects.link(cam);s.camera=cam
    s.render.engine="CYCLES";s.cycles.samples=samples;s.cycles.use_denoising=False
    s.render.resolution_x=1200;s.render.resolution_y=850;s.render.resolution_percentage=100
    s.render.use_border=False;s.render.image_settings.file_format="PNG"
    out=Path(out).resolve();out.mkdir(parents=True,exist_ok=True)
    for n,pos,look,l in (("north-garden-aerial",(451,-1,37),(497,-36,3.0),38),
                         ("north-garden-ground",(500,-46,6.5),(493,-23,2.0),31)):
        cam.location=pos;cam.rotation_euler=(Vector(look)-cam.location).to_track_quat("-Z","Y").to_euler();cam.data.type="PERSP";cam.data.lens=l;cam.data.clip_end=650
        s.render.filepath=str(out/(n+".png"));bpy.ops.render.render(write_still=True)
if __name__=="__main__":
    a=sys.argv[sys.argv.index("--")+1:];render(a[0],int(a[1]) if len(a)>1 else 48)
