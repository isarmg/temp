"""Render the newly verified B009 court from an opened integrated file."""
import sys
from pathlib import Path
import bpy
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_teach2_south_lawn import check_teach2_south_lawn

def render(out):
    scene=next(s for s in bpy.data.scenes if s.name.startswith("主场景"))
    bpy.context.window.scene=scene
    print("B009 east lawn:",check_teach2_south_lawn(scene),flush=True)
    # No geometry or material substitutions: use the published exterior and light rig.
    c=bpy.data.objects.new("临时相机 · 教2南院东草带",bpy.data.cameras.new("南院照片同侧"))
    scene.collection.objects.link(c)
    scene.camera=c
    c.location=(415.4,164.0,8.1)
    c.rotation_euler=(Vector((419.3,185.8,5.1))-c.location).to_track_quat("-Z","Y").to_euler()
    c.data.lens=25
    c.data.clip_end=600
    scene.render.engine="CYCLES"
    scene.cycles.samples=32
    scene.cycles.use_denoising=False
    scene.render.resolution_x=1440
    scene.render.resolution_y=850
    scene.render.resolution_percentage=100
    scene.render.use_border=False
    scene.render.image_settings.file_format="PNG"
    scene.render.filepath=str(Path(out).resolve())
    bpy.ops.render.render(write_still=True)

if __name__=="__main__":
    render(sys.argv[sys.argv.index("--")+1])
