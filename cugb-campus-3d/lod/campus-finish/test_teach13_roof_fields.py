import bpy,sys,json,hashlib
from pathlib import Path
p=Path(__file__).resolve().parent;sys.path.insert(0,str(p))
from refine_teach13_roof_fields import apply,check
s=bpy.context.scene
def sig(o):
 h=hashlib.sha256(str((o.name,tuple(tuple(row)for row in o.matrix_world),o.hide_render)).encode())
 if o.type=='MESH':
  for v in o.data.vertices:h.update(str(tuple(v.co)).encode())
  for f in o.data.polygons:h.update(str((tuple(f.vertices),f.material_index)).encode())
 return h.hexdigest()
if sys.argv[-1]=='apply':
 old={o.name:sig(o)for o in s.objects};res=apply(s)
 assert len(s.objects)==len(old)+3 and all(sig(s.objects[n])==v for n,v in old.items())
 json.dump({'old':old,'new':res},open(p/'teach13-state.json','w'),ensure_ascii=False)
 bpy.ops.wm.save_as_mainfile(filepath=str(p/'teach13-roof-fixture.blend'),compress=True)
else:
 a=json.load(open(p/'teach13-state.json'));assert all(sig(s.objects[n])==v for n,v in a['old'].items()) and check(s)==a['new']
 print('REOPEN OLD SIGNATURES PASS',len(a['old']),flush=True)
