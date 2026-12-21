"""Render the opened Blender model, never modifying the saved model."""
from pathlib import Path
import sys
import bpy
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).parent))
from refine_jinshiping_east import check_jinshiping_east


if __name__=="__main__":
    out=Path(sys.argv[sys.argv.index('--')+1]).resolve()
    s=next(x for x in bpy.data.scenes if x.name.startswith("主场景"))
    print(check_jinshiping_east(s),flush=True)
    for o in s.objects:
        if o.type not in {"MESH","FONT","CURVE"}: continue
        b=[o.matrix_world@Vector(p) for p in o.bound_box]
        if (max(v.x for v in b)<295 or min(v.x for v in b)>378 or
            max(v.y for v in b)<97 or min(v.y for v in b)>146):o.hide_render=True
    cam=bpy.data.objects.new("临时东展位摄像机",bpy.data.cameras.new("临时东展位摄像机"))
    s.collection.objects.link(cam);s.camera=cam
    cam.location=(340,145,32)
    cam.rotation_euler=(Vector((337.5,116.1,.9))-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.type="ORTHO";cam.data.ortho_scale=62
    for x in (312,338,364):
        l=bpy.data.lights.new("临时补光","AREA");l.energy=1800;l.shape="DISK";l.size=10
        o=bpy.data.objects.new("临时补光",l);s.collection.objects.link(o);o.location=(x,123,15)
        o.rotation_euler=(Vector((x,117,0))-o.location).to_track_quat('-Z','Y').to_euler()
    s.render.engine="CYCLES";s.cycles.device="CPU"
    s.cycles.samples=16;s.cycles.use_denoising=False
    s.render.resolution_x=1520;s.render.resolution_y=780;s.render.resolution_percentage=100
    s.render.image_settings.file_format="PNG"
    s.render.filepath=str(out);bpy.ops.render.render(write_still=True,scene=s.name)
