import bpy,sys,os,json,gzip,pathlib,hashlib
p=pathlib.Path(__file__).parent;sys.path[:0]=[str(p),os.environ['CUGB_FALLBACK']]
from refine_teach10_west_apron_2027 import apply_teach10_west_apron_2027,check_teach10_west_apron_2027
from check_teach10 import check_teach10
from refine_teach10_planter import check_teach10_planter
layers=json.load(gzip.open(os.environ['CUGB_LAYERS'],'rt'));s=bpy.context.scene
mode=sys.argv[sys.argv.index('--')+1];dest=os.environ['CUGB_CANDIDATE']
def sig(o):
 return hashlib.sha256(repr((tuple(tuple(r) for r in o.matrix_world),o.hide_render,o.hide_viewport,[(tuple(v.co)) for v in o.data.vertices] if o.type=='MESH' else [],[(tuple(f.vertices),f.material_index) for f in o.data.polygons] if o.type=='MESH' else [],[(m.link,m.material.name) for m in o.material_slots] if o.type=='MESH' else [],tuple((m.name,m.type,m.show_viewport,m.show_render) for m in o.modifiers))).encode()).hexdigest()
if mode=='apply':
 before={o.name:sig(o) for o in s.objects};print('BASE',len(before),flush=True)
 apply_teach10_west_apron_2027(s,layers);bpy.context.view_layer.update()
 assert all(sig(s.objects[n])==v for n,v in before.items());s['TEACH10_APRON_FIXTURE_ORIGINAL']=json.dumps(before)
 print('APPLY',check_teach10_west_apron_2027(s,layers),flush=True)
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=dest,compress=True)
else:
 before=json.loads(s['TEACH10_APRON_FIXTURE_ORIGINAL']);assert all(sig(s.objects[n])==v for n,v in before.items());print('PRESERVED',len(before),flush=True)
 print('READBACK',check_teach10_west_apron_2027(s,layers),flush=True)
 print('LEGACY_PORTAL',check_teach10(s,layers),flush=True)
 print('LEGACY_PLANTER',check_teach10_planter(s,layers),flush=True)
