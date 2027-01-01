import bpy,sys,os,json,gzip,pathlib,hashlib
p=pathlib.Path(__file__).parent;sys.path[:0]=[str(p),os.environ['CUGB_FALLBACK'],str(pathlib.Path(os.environ['CUGB_FALLBACK']).parent)]
from refine_teach3_side_entry_relocate_2027 import apply_teach3_side_entry_relocate_2027,check_teach3_side_entry_relocate_2027
from check_teaching_corners import check_teaching_corners
from refine_teach3_west_wing_return import check_teach3_west_wing_return
from refine_teach3_north_lawn import check_teach3_north_lawn
from refine_teach3_side_entry_relocate_2027 import MOVED_PREFIX
layers=json.load(gzip.open(os.environ['CUGB_LAYERS'],'rt'));s=bpy.context.scene
mode=sys.argv[sys.argv.index('--')+1];dest=os.environ['CUGB_CANDIDATE']
def sig(o):
 return hashlib.sha256(repr((tuple(tuple(r) for r in o.matrix_world),o.hide_render,o.hide_viewport,[(tuple(v.co)) for v in o.data.vertices] if o.type=='MESH' else [],[(tuple(f.vertices),f.material_index) for f in o.data.polygons] if o.type=='MESH' else [],[(m.link,m.material.name) for m in o.material_slots] if o.type=='MESH' else [],tuple((m.name,m.type,m.show_viewport,m.show_render) for m in o.modifiers))).encode()).hexdigest()
if mode=='apply':
 before={o.name:sig(o) for o in s.objects if not o.name.startswith(MOVED_PREFIX)};print('BASE',len(before),flush=True)
 apply_teach3_side_entry_relocate_2027(s,layers);bpy.context.view_layer.update()
 assert all(sig(s.objects[n])==v for n,v in before.items());s['TEACH3_DOOR_FIXTURE_ORIGINAL']=json.dumps(before)
 print('APPLY',check_teach3_side_entry_relocate_2027(s,layers),flush=True)
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=dest,compress=True)
else:
 before=json.loads(s['TEACH3_DOOR_FIXTURE_ORIGINAL']);assert all(sig(s.objects[n])==v for n,v in before.items());print('PRESERVED',len(before),flush=True)
 print('READBACK',check_teach3_side_entry_relocate_2027(s,layers),flush=True)
 print('OLD_CORNERS',check_teaching_corners(s,layers),flush=True)
 print('OLD_RETURN',check_teach3_west_wing_return(s,layers),flush=True)
 print('OLD_LAWN',check_teach3_north_lawn(s,layers),flush=True)
