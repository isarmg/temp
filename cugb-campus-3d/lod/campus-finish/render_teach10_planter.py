"""Render the actual installed B033 planter and unchanged portal together."""
import argparse,gzip,json,sys
from pathlib import Path
import bpy
from mathutils import Vector
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent),str(HERE.parent.parent)]
from refine_teach10 import face
from refine_teach10_planter import COL
p=argparse.ArgumentParser(description=__doc__)
p.add_argument("output",type=Path)
a=p.parse_args(sys.argv[sys.argv.index("--")+1:])
scene=next(s for s in bpy.data.scenes if s.name.startswith("主场景"))
assert bpy.data.collections.get(COL)
with gzip.open(HERE.parent/"conference-east"/"scope-layers.json.gz","rt") as f:
    layers=json.load(f)
f=face(layers)
data=bpy.data.cameras.new("教10楼 · 花池呈现")
cam=bpy.data.objects.new(data.name,data)
scene.collection.objects.link(cam)
cam.location=f.p(24.7,13.5,3.5)
cam.rotation_euler=(f.p(16.3,2.5,2.10)-cam.location).to_track_quat("-Z","Y").to_euler()
cam.data.lens=33
scene.camera=cam
scene.render.engine="CYCLES"
scene.cycles.samples=24
scene.cycles.use_denoising=False
scene.render.resolution_x=1400
scene.render.resolution_y=1000
scene.render.resolution_percentage=100
scene.render.image_settings.file_format="PNG"
scene.render.filepath=str(a.output.resolve())
if bpy.context.window: bpy.context.window.scene=scene
bpy.ops.render.render(write_still=True)
