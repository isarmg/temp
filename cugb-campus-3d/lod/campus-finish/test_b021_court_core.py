import bpy,sys,json
from pathlib import Path
P=Path(__file__).resolve().parent
SRC=Path('/workspace/scratch/43774610e530/campus-root-0101c/seventh-source/cugb-campus-3d')
sys.path[:0]=[str(P),str(SRC/'lod/campus-finish'),str(SRC/'lod')]
from refine_b021_court_core import *
from refine_dorm17_east import read_layers
from check_dorm17_southwest import check_dorm17_southwest
layers=read_layers(SRC/'lod/conference-east/scope-layers.json.gz')
s=bpy.context.scene
if not bpy.data.collections.get(COL):
 before={o.name:(sig(o),tuple(o.matrix_world.translation)) for o in s.objects if o.type=='MESH'}
 print('old SW check before',check_dorm17_southwest(s,layers),flush=True)
 out=apply_b021_court_core(s,s.collection,layers)
 for name,value in before.items():
  o=s.objects[name];assert (sig(o),tuple(o.matrix_world.translation))==value
 print('old signatures',len(before),flush=True)
 print('old SW check after',check_dorm17_southwest(s,layers),flush=True)
 bpy.ops.wm.save_as_mainfile(filepath=str(P/'b021-court-tested.blend'))
else:
 out=check_b021_court_core(s,layers);print('old SW check reopen',check_dorm17_southwest(s,layers),flush=True)
 print('reopen verified',flush=True)
print(json.dumps(out,ensure_ascii=False),flush=True)
