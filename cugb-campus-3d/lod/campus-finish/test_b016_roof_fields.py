import bpy,sys,json,hashlib
from pathlib import Path
p=Path(__file__).resolve().parent
sys.path.insert(0,str(p))
from refine_b016_roof_fields import apply,check,COL
s=bpy.context.scene
def signature(o):
 h=hashlib.sha256(str((o.name,tuple(tuple(row) for row in o.matrix_world),o.hide_render)).encode())
 if o.type=='MESH':
  for v in o.data.vertices:h.update(str(tuple(v.co)).encode())
  for f in o.data.polygons:h.update(str((tuple(f.vertices),f.material_index)).encode())
 return h.hexdigest()
mode=sys.argv[-1]
if mode=='apply':
 old={o.name:signature(o)for o in s.objects};r=apply(s)
 assert len(s.objects)==len(old)+5 and all(signature(s.objects[n])==v for n,v in old.items())
 json.dump({'old':old,'new':r},open(p/'library-state.json','w'),ensure_ascii=False)
 bpy.ops.wm.save_as_mainfile(filepath=str(p/'library-new-fixture.blend'),compress=True)
else:
 a=json.load(open(p/'library-state.json'));assert all(signature(s.objects[n])==v for n,v in a['old'].items())
 assert check(s)==a['new']
 print('REOPEN AND ORIGINAL SIGNATURES PASS',len(a['old']),flush=True)
