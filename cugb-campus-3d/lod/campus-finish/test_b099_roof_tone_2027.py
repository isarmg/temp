import bpy,sys,os,json,gzip,pathlib
p=pathlib.Path(__file__).parent;sys.path.insert(0,str(p))
from refine_b099_roof_tone_2027 import apply_b099_roof_tone_2027,check_b099_roof_tone_2027,_root
layers=json.load(gzip.open(os.environ['CUGB_LAYERS'],'rt'));s=bpy.context.scene
mode=sys.argv[sys.argv.index('--')+1];dest=os.environ['CUGB_CANDIDATE']
from hashlib import sha256
def snapshot(o):
 return sha256(repr((tuple(tuple(r) for r in o.matrix_world),o.hide_render,o.hide_viewport,[(tuple(v.co)) for v in o.data.vertices] if o.type=='MESH' else [],[(tuple(f.vertices),f.material_index) for f in o.data.polygons] if o.type=='MESH' else [],[(m.link,m.material.name) for m in o.material_slots] if o.type=='MESH' else [])).encode()).hexdigest()
if mode=='apply':
 root=_root(s);before={o.name:snapshot(o) for o in s.objects if o!=root};apply_b099_roof_tone_2027(s,layers);bpy.context.view_layer.update()
 assert before=={o.name:snapshot(o) for o in s.objects if o!=root}
 s['B099_fixture_unchanged_others']=json.dumps(before)
 print('UNCHANGED',len(before),flush=True);print(check_b099_roof_tone_2027(s,layers),flush=True)
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=dest,compress=True)
else:
 root=_root(s);before=json.loads(s['B099_fixture_unchanged_others']);assert before=={o.name:snapshot(o) for o in s.objects if o!=root}
 print('READBACK_UNCHANGED',len(before),flush=True)
 print('READBACK',check_b099_roof_tone_2027(s,layers),flush=True)
 if os.environ.get('CUGB_B100_MODULE'):
  sys.path.insert(0,os.environ['CUGB_B100_MODULE']);sys.path.append(str(pathlib.Path(os.environ['CUGB_LAYERS']).parents[1]/'campus-finish'));from refine_b100_gable_2027 import check_b100_gable_2027
  print('PRIOR_B100',check_b100_gable_2027(s,layers),flush=True)
