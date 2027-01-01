import bpy,sys,os,json,gzip,pathlib,hashlib
p=pathlib.Path(__file__).parent;sys.path[:0]=[str(p),os.environ['CUGB_FALLBACK']]
from refine_ne_west_roof_gable_2027 import apply_ne_west_roof_gable_2027,check_ne_west_roof_gable_2027,records,MASK
from check_ne_gate_low_rows import check_rendered_ne_rows
from check_ne_gate_parcel_strip import check_rendered_ne_parcel
layers=json.load(gzip.open(os.environ['CUGB_LAYERS'],'rt'));s=bpy.context.scene
mode=sys.argv[sys.argv.index('--')+1];dest=os.environ['CUGB_CANDIDATE']
def sig(o):
 return hashlib.sha256(repr((tuple(tuple(r) for r in o.matrix_world),o.hide_render,o.hide_viewport,[(tuple(v.co)) for v in o.data.vertices] if o.type=='MESH' else [],[(tuple(f.vertices),f.material_index) for f in o.data.polygons] if o.type=='MESH' else [],[(m.link,m.material.name) for m in o.material_slots] if o.type=='MESH' else [],tuple((m.name,m.type,m.show_viewport,m.show_render) for m in o.modifiers if m.name!=MASK))).encode()).hexdigest()
if mode=='apply':
 before={o.name:sig(o) for o in s.objects};print('BASE',len(before),flush=True)
 print('OLD_BASELINE',check_rendered_ne_rows(s),flush=True)
 print('PARCEL_BASELINE',check_rendered_ne_parcel(s,layers),flush=True)
 apply_ne_west_roof_gable_2027(s,layers);bpy.context.view_layer.update()
 assert all(sig(s.objects[n])==v for n,v in before.items());s['NE_WEST_FIXTURE_ORIGINAL']=json.dumps(before)
 print('APPLY',check_ne_west_roof_gable_2027(s,layers),flush=True);print('OLD',check_rendered_ne_rows(s),flush=True)
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=dest,compress=True)
else:
 before=json.loads(s['NE_WEST_FIXTURE_ORIGINAL']);assert all(sig(s.objects[n])==v for n,v in before.items());print('PRESERVED',len(before),flush=True)
 print('READBACK',check_ne_west_roof_gable_2027(s,layers),flush=True);print('OLD READBACK',check_rendered_ne_rows(s),flush=True)
 print('PARCEL_READBACK',check_rendered_ne_parcel(s,layers),flush=True)
