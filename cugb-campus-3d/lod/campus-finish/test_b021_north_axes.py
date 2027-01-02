import bpy,sys,json,importlib
from pathlib import Path
P=Path(__file__).resolve().parent
Q=P.parent/'campus-recover-0102/stage109-111/cugb-campus-3d'
sys.path[:0]=[str(P),str(Q/'lod/campus-finish'),str(Q/'lod'),str(Q)]
from refine_dorm17_east import read_layers
from refine_b021_north_axes import *
from refine_b021_south_roof_fields import apply_b021_south_roof_fields
from refine_b021_north_roof import apply_b021_north_roof, check_b021_north_roof
L=read_layers(Q/'lod/conference-east/scope-layers.json.gz')
s=bpy.context.scene
def oldchecks():
 out={}
 for name in ('check_dorm17_east','check_dorm17_northeast','check_dorm17_west','check_dorm17_south_upper','check_dorm17_south_lower','check_dorm17_southwest','check_dorm17_north_door','check_dorm17_ne_entry'):
  f=getattr(importlib.import_module(name),name)
  out[name]=f(s,L)
 return out

if '--cold' not in sys.argv:
 print('existing north',check_dorm17_north(s,L),flush=True)
 print('south roof',apply_b021_south_roof_fields(s,s.collection,L),flush=True)
 print('north roof',apply_b021_north_roof(s,s.collection,L),flush=True)
 pre=oldchecks();print('old B021 wall before',json.dumps(pre,ensure_ascii=False),flush=True)
 print('apply',json.dumps(apply_b021_north_axes(s,s.collection,L),ensure_ascii=False),flush=True)
 post=oldchecks();assert pre==post;print('old B021 wall after',json.dumps(post,ensure_ascii=False),flush=True)
 bpy.ops.wm.save_as_mainfile(filepath=str(P/'result.blend'),compress=True)
else:
 print('cold',json.dumps(check_b021_north_axes(s,L),ensure_ascii=False),flush=True)
 print('old B021 wall cold',json.dumps(oldchecks(),ensure_ascii=False),flush=True)
 print('roof replay',check_b021_north_roof(s,L),flush=True)
