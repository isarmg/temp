"""Actual static render of the westward end wing, no modifications saved."""
from pathlib import Path
import gzip,json,sys
import bpy
from mathutils import Vector
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
if __name__=="__main__" and "--" in sys.argv:
    lod=Path(sys.argv[sys.argv.index("--")+1]).resolve().parent.parent
    sys.path[:0]=[str(lod/"campus-finish"),str(lod),str(lod.parent)]
from refine_teach5_west_south import get_context
from check_teach5_west_south import check_teach5_west_south

def render(scene,data,out,samples=32):
    bpy.context.window.scene=scene
    print("RENDER_CHECK",check_teach5_west_south(scene,data),flush=True)
    _,_,origin,u,v=get_context(scene,data)
    def p(x,d,z):return origin+u*x+v*d+Vector((0,0,z))
    cam=bpy.data.objects.new("临时相机 · 教5西南端翼",bpy.data.cameras.new("教5西南端翼"))
    scene.collection.objects.link(cam);scene.camera=cam
    cam.location=p(-40.0,-48.0,16.9)
    cam.rotation_euler=(p(-39.9,-21.8,13.8)-cam.location).to_track_quat("-Z","Y").to_euler()
    cam.data.lens=45;cam.data.clip_end=500
    scene.render.engine="CYCLES"
    scene.cycles.samples=samples
    scene.cycles.use_denoising=False
    scene.cycles.max_bounces=4
    scene.render.resolution_x=1100;scene.render.resolution_y=850
    scene.render.resolution_percentage=100;scene.render.use_border=False
    scene.render.image_settings.file_format="PNG"
    scene.render.filepath=str(Path(out).resolve())
    bpy.ops.render.render(write_still=True)

if __name__=="__main__":
    args=sys.argv[sys.argv.index("--")+1:]
    with gzip.open(args[0],"rt") as fp:data=json.load(fp)
    scene,=[s for s in bpy.data.scenes if any(o.get("档案编号")=="B006" for o in s.objects)]
    render(scene,data,args[1],int(args[2]) if len(args)>2 else 32)
