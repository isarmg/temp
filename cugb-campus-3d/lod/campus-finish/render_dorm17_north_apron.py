"""Two actual candidate views; camera changes are not saved to the release."""
import bpy,sys,gzip,json
from pathlib import Path
from mathutils import Vector
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from dorm17_north_apron import check
args=sys.argv[sys.argv.index('--')+1:];layers,out=args[:2];only=args[2] if len(args)>2 and args[2]!='both' else None;samples=int(args[3]) if len(args)>3 else 12;out=Path(out);out.mkdir(parents=True,exist_ok=True)
scene=next(s for s in bpy.data.scenes if s.name.startswith('主场景'));bpy.context.window.scene=scene
with gzip.open(layers,'rt') as f:data=json.load(f)
print(check(scene,data),flush=True)
camera=bpy.data.objects.new('临时相机 · 学17北院',bpy.data.cameras.new('学17北院'))
scene.collection.objects.link(camera);scene.camera=camera
scene.render.engine='CYCLES';scene.cycles.samples=samples;scene.cycles.use_denoising=False
scene.render.resolution_x=850;scene.render.resolution_y=600;scene.render.resolution_percentage=100;scene.render.use_border=False
scene.render.image_settings.file_format='PNG';camera.data.type='ORTHO';camera.data.clip_end=600
for name,pos,look,scale in [('apron-oblique',(120,365,40),(74,326,1),64),('apron-plan',(74,327,85),(74,327,0),62)]:
    if only is not None and name!=only:continue
    camera.location=pos;camera.rotation_euler=(Vector(look)-camera.location).to_track_quat('-Z','Y').to_euler()
    camera.data.ortho_scale=scale;scene.render.filepath=str((out/(name+'.png')).resolve())
    bpy.ops.render.render(write_still=True)
