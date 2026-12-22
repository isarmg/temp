"""Real-scene render of the reconstructed bamboo entrance and seat recess."""
from pathlib import Path
import sys,bpy
from mathutils import Vector
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent),str(HERE.parent.parent)]
from jingyuan_bamboo_walk import verify
def render(out,samples=48):
    scene=next(s for s in bpy.data.scenes if s.name.startswith("主场景"))
    bpy.context.window.scene=scene
    print("JINGYUAN",verify(scene),flush=True)
    camera=bpy.data.objects.new("临时相机 · 晶园竹径",bpy.data.cameras.new("晶园竹径"))
    scene.collection.objects.link(camera);scene.camera=camera
    scene.render.engine="CYCLES";scene.cycles.samples=samples;scene.cycles.use_denoising=False
    scene.render.resolution_x=1200;scene.render.resolution_y=850;scene.render.resolution_percentage=100
    scene.render.use_border=False;scene.render.image_settings.file_format="PNG"
    out=Path(out).resolve();out.mkdir(parents=True,exist_ok=True)
    for name,pos,look,lens in (("entry",(397.4,97.2,2.25),(390.8,96.55,1.15),32),
                              ("oblique",(414.5,82.0,22.0),(396.4,94.5,0.6),39),
                              ("seat",(392.4,96.42,1.65),(389.9,97.0,.75),31)):
        camera.location=pos;camera.rotation_euler=(Vector(look)-camera.location).to_track_quat("-Z","Y").to_euler();camera.data.type="PERSP";camera.data.lens=lens;camera.data.clip_end=600
        scene.render.filepath=str(out/(name+".png"));bpy.ops.render.render(write_still=True)
if __name__=="__main__":
    a=sys.argv[sys.argv.index("--")+1:];render(a[0],int(a[1]) if len(a)>1 else 48)
