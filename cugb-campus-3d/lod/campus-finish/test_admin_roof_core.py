import bpy,sys,json,hashlib
from pathlib import Path
import argparse
parser=argparse.ArgumentParser()
parser.add_argument('mode',choices=['apply','reopen'])
parser.add_argument('--out',type=Path,required=True)
a=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
p=a.out.resolve();p.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_admin_roof_core import apply,check,COL
s=bpy.context.scene
def sigs():
 result={}
 for o in s.objects:
  if o.name.startswith('B018') or o.name.startswith('政楼'):
   h=hashlib.sha256(str((o.name, tuple(tuple(row) for row in o.matrix_world),o.hide_render,o.hide_viewport,tuple(c.name for c in o.users_collection))).encode())
   if o.type=='MESH':
    for v in o.data.vertices:h.update(str(tuple(v.co)).encode())
    for f in o.data.polygons:h.update(str((tuple(f.vertices),f.material_index)).encode())
   result[o.name]=h.hexdigest()
 return result
mode=a.mode
if mode=='apply':
 a=sigs();n=len(s.objects);assert len(bpy.data.scenes)==22
 r=apply(s);assert sigs()==a
 assert len(s.objects)==n+2 and len(bpy.data.scenes)==22
 json.dump({'old':a,'new':r,'outdoor':len(s.objects)},open(p/'admin-next-state.json','w'),ensure_ascii=False)
 bpy.ops.wm.save_as_mainfile(filepath=str(p/'admin-next.blend'),compress=True)
else:
 a=json.load(open(p/'admin-next-state.json'));assert sigs()==a['old'] and check(s)==a['new']
 assert len(s.objects)==a['outdoor'] and len(bpy.data.scenes)==22
 print('reopen admin new and',len(a['old']),'old signatures',flush=True)
