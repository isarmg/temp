"""Two unchanged-scene renders of the B028 north junction from an opened model."""
import bpy
import gzip
import json
import sys
from mathutils import Vector
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from dorm16_forecourt import check

def render(out):
    scene=next(s for s in bpy.data.scenes if s.name.startswith("主场景"))
    bpy.context.window.scene=scene
    with gzip.open(HERE.parent/"conference-east"/"scope-layers.json.gz","rt") as stream:
        data=json.load(stream)
    print("B028 NORTH SEAM",check(scene,data),flush=True)
    cam=bpy.data.objects.new("临时相机 · 学16北接缝",bpy.data.cameras.new("学16北接缝"))
    scene.collection.objects.link(cam)
    scene.camera=cam
    scene.render.engine="CYCLES"
    scene.cycles.samples=48
    scene.cycles.use_denoising=False
    scene.render.resolution_x=1200
    scene.render.resolution_y=850
    scene.render.resolution_percentage=100
    scene.render.use_border=False
    scene.render.image_settings.file_format="PNG"
    out=Path(out).resolve()
    out.mkdir(parents=True,exist_ok=True)
    for name,pos,look,scale in (("north-seam",(69,134,23),(87.5,112,0),28),
                               ("north-plan",(87.5,112,70),(87.5,112,0),25)):
        cam.location=pos
        cam.rotation_euler=(Vector(look)-cam.location).to_track_quat("-Z","Y").to_euler()
        cam.data.type="ORTHO"
        cam.data.ortho_scale=scale
        cam.data.clip_end=600
        scene.render.filepath=str(out/(name+".png"))
        bpy.ops.render.render(write_still=True)

if __name__=="__main__":
    render(sys.argv[sys.argv.index("--")+1])
