"""Run on the actual previously published scene, save, and reopen independently."""
import gzip,json,sys,hashlib
from array import array
from pathlib import Path
import bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_b007_north_recess import COL, apply_b007_north_recess, check_b007_north_recess
from check_teaching_1 import check as check_south
from check_teach1_west import check_teach1_west
from check_teaching_corners import check_teaching_corners
mode,path,*args=sys.argv[sys.argv.index('--')+1:]
with gzip.open(path,'rt') as f:layers=json.load(f)
s=bpy.context.scene

def signature(o):
    h=hashlib.sha256()
    if o.type=='MESH':
        for seq,field,mult,dt in [(o.data.vertices,'co',3,'f'),(o.data.loops,'vertex_index',1,'i'),(o.data.polygons,'loop_total',1,'i'),(o.data.polygons,'material_index',1,'i')]:
            a=array(dt,[0])*(len(seq)*mult);seq.foreach_get(field,a);h.update(a.tobytes())
    return (o.type,h.hexdigest(),str(o.matrix_world),tuple(c.name for c in o.users_collection),o.parent.name if o.parent else None,o.hide_viewport,o.hide_render)

def prior_checks():
    print('SOUTH ORIGINAL',check_south(s),flush=True)
    print('WEST ORIGINAL',json.dumps(check_teach1_west(s,layers),ensure_ascii=False),flush=True)
    print('EAST ORIGINAL',check_teaching_corners(s,layers),flush=True)

if mode=='actual':
    sig={o.name:signature(o) for o in s.objects};scenes=len(bpy.data.scenes)
    print('BASE',len(sig),'SCENES',scenes,flush=True)
    print('APPLY',apply_b007_north_recess(s,s.collection,layers),flush=True)
    assert all(signature(s.objects[n])==v for n,v in sig.items())
    assert len(bpy.data.scenes)==scenes
    print('PRESERVED',len(sig),'original scene objects',flush=True)
    print('NEW',check_b007_north_recess(s,layers),flush=True)
    prior_checks()
    if args:
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.wm.save_as_mainfile(filepath=str(Path(args[0]).resolve()),compress=True)
elif mode=='readback':
    print('REOPEN',check_b007_north_recess(s,layers),flush=True)
    prior_checks();print('OBJECTS',len(s.objects),'SCENES',len(bpy.data.scenes),flush=True)
else:raise ValueError(mode)
