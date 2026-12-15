"""Two in-memory QA views. No camera/lighting change is saved to the model.
blender -b LIBRARY.blend -t 2 --python-exit-code 3 -P render_library_terrace.py -- OUT_DIR [samples] [width]
"""
import sys
from pathlib import Path
import bpy
from mathutils import Vector

def main():
    args=sys.argv[sys.argv.index("--")+1:]
    out=Path(args[0]).resolve()
    out.mkdir(exist_ok=True,parents=True)
    sc=bpy.context.scene
    # Raking light on each inspected side in this QA process only.
    key=sc.objects.get("主光 · 柔和日照")
    cam=sc.objects["图书馆 · 南向阶梯"]
    sc.camera=cam
    sc.render.engine='CYCLES'
    sc.cycles.samples=int(args[1]) if len(args)>1 else 24
    sc.cycles.max_bounces=3
    sc.cycles.use_denoising=False
    sc.cycles.use_adaptive_sampling=True
    sc.cycles.adaptive_threshold=.035
    sc.cycles.seed=756
    r=sc.render
    r.use_persistent_data=True
    r.use_border=False
    r.film_transparent=False
    r.image_settings.file_format="JPEG"
    r.image_settings.quality=97
    r.image_settings.color_mode="RGB"
    r.resolution_percentage=100
    r.resolution_x=int(args[2]) if len(args)>2 else 1440
    r.resolution_y=int(r.resolution_x*.67)
    cam.data.clip_start=.1
    cam.data.clip_end=1000
    cam.data.sensor_width=36
    cam.data.sensor_fit="HORIZONTAL"
    cam.data.shift_x=0
    for view,eye,target,lens,shift in (
        ("b016-terrace-east",(291.2,156.45,2.46),(277.74,156.58,2.46),30.4,.053),
        ("b016-terrace-west",(220.24,155.64,2.66),(233.69,156.59,2.66),30.4,.048),
    ):
        if key:key.rotation_euler=Vector((-.78 if eye[0]>250 else .78,.58,-1.04)).to_track_quat("-Z","Y").to_euler()
        cam.location=eye
        cam.rotation_euler=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
        cam.data.lens=lens
        cam.data.shift_y=shift
        r.filepath=str(out/(view+".jpg"))
        bpy.ops.render.render(write_still=True)
if __name__=="__main__":
    main()
