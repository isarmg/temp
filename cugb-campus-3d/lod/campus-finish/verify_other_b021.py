import bpy,sys,importlib,json
from pathlib import Path
S=Path('/workspace/scratch/43774610e530/campus-root-0101c/seventh-source/cugb-campus-3d')
sys.path[:0]=[str(S/'lod/campus-finish'),str(S/'lod')]
from refine_dorm17_east import read_layers
L=read_layers(S/'lod/conference-east/scope-layers.json.gz')
for n in ('check_dorm17_east','check_dorm17_northeast','check_dorm17_west','check_dorm17_south_upper','check_dorm17_south_lower','check_dorm17_north_door','check_dorm17_ne_entry'):
 f=getattr(importlib.import_module(n),n)
 try:
  r=f(bpy.context.scene,L);print(n,'PASS',r,flush=True)
 except Exception as e:
  print(n,'FIXTURE LIMIT OR FAIL',type(e).__name__,repr(e),flush=True)
