"""Render the actual opened release geometry, without changing the Blender file."""
from pathlib import Path
import sys
import bpy
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).parent))
from refine_yaolan_stone import check_yaolan_stone

if __name__=="__main__":
    p=sys.argv[sys.argv.index('--')+1]
    s=next(z for z in bpy.data.scenes if z.name.startswith("主场景"))
    print(check_yaolan_stone(s),flush=True)
    # Temporary local render crop; original geometry and final asset are never saved here.
    for o in s.objects:
        if o.type not in {"MESH","FONT","CURVE"}:continue
        b=[o.matrix_world@Vector(p) for p in o.bound_box]
        if (max(v.x for v in b)<91 or min(v.x for v in b)>146 or
            max(v.y for v in b)<105 or min(v.y for v in b)>153):
            o.hide_render=True
    cam=bpy.data.objects.new("临时摄像机",bpy.data.cameras.new("临时摄像机"))
    s.collection.objects.link(cam);s.camera=cam
    cam.location=(122.1,124.7,2.3)
    cam.rotation_euler=(Vector((117.2,129.6,1.35))-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=47
    s.render.engine="CYCLES";s.cycles.device="CPU"
    s.cycles.samples=16;s.cycles.use_denoising=False
    fill=bpy.data.lights.new("临时正面补光","AREA");fill.energy=390;fill.shape="DISK";fill.size=4
    emitter=bpy.data.objects.new("临时正面补光",fill);s.collection.objects.link(emitter)
    emitter.location=(122.0,126.1,5.5)
    emitter.rotation_euler=(Vector((117.4,129.38,1.2))-emitter.location).to_track_quat('-Z','Y').to_euler()
    s.render.resolution_x=1120;s.render.resolution_y=780;s.render.resolution_percentage=100
    s.render.image_settings.file_format="PNG"
    s.render.filepath=str(Path(p).resolve());bpy.ops.render.render(write_still=True,scene=s.name)
