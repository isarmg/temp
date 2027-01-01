"""Real fixture or integrated entry point; use -- apply OUT or -- readback."""
import bpy,sys,hashlib
from array import array
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent),str(HERE.parents[1])]
from refine_east_gate_lawn_overlap import *
from check_east_gate_fixed import check_east_gate_fixed
from refine_east_gate_fixed_north import check_east_gate_fixed_north
from refine_east_gate_garden_stones import check_east_gate_garden_stones
from refine_east_gate_north_rock import check_east_gate_north_rock
from refine_east_gate_south_hut_windows import check_east_gate_south_hut_windows
from refine_east_gate_south_hut import check_east_gate_south_hut
from refine_east_gate_info_cabinet import check_east_gate_info_cabinet
from check_east_gate_letters import check_east_gate_letters
s=bpy.context.scene
mode,*args=sys.argv[sys.argv.index('--')+1:]
def sig(o,cache):
 h=''
 if o.type=='MESH':
  h=cache.get(o.data.name)
  if h is None:
   hs=hashlib.sha256()
   for seq,field,n,t in ((o.data.vertices,'co',3,'f'),(o.data.loops,'vertex_index',1,'i'),(o.data.polygons,'loop_total',1,'i'),(o.data.polygons,'material_index',1,'i')):
    a=array(t,[0])*(len(seq)*n);seq.foreach_get(field,a);hs.update(a.tobytes())
   h=hs.hexdigest();cache[o.data.name]=h
 return (o.type,h,str(o.matrix_world),o.parent.name if o.parent else None,o.hide_render,o.hide_viewport,tuple(c.name for c in o.users_collection),tuple((m.name,m.type,m.show_viewport,m.show_render) for m in o.modifiers))
def oldchecks():
 for fn in (check_east_gate_fixed,check_east_gate_fixed_north,check_east_gate_garden_stones,check_east_gate_north_rock,check_east_gate_south_hut,check_east_gate_south_hut_windows,check_east_gate_info_cabinet,check_east_gate_letters):print('OLD',fn.__name__,fn(s),flush=True)
if mode=='apply':
 ca={};before={o.name:sig(o,ca) for o in s.objects};print('BASE',len(before),flush=True)
 print('APPLY',apply_east_gate_lawn_overlap(s,s.collection),flush=True)
 ca={};assert len(s.objects)==len(before)+1
 for n,v in before.items():
  after=sig(s.objects[ARCHIVE if n==MAIN else n],ca)
  if n==MAIN:assert v[:4]==after[:4] and after[4:6]==(True,True) and v[7]==after[7]
  elif n in LEGACY:assert v[:5]==after[:5] and after[5] and v[6:]==after[6:]
  else:assert v==after,(n,v,after)
 print('UNCHANGED_FULL_SIGNATURES',len(before)-1-len(LEGACY),'ORIGINAL_ALL_MESHES',len(before),flush=True)
 oldchecks()
 if args:bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(Path(args[0]).resolve()),compress=True)
elif mode=='readback':
 print('REOPEN',check_east_gate_lawn_overlap(s),flush=True);oldchecks()
else:raise ValueError(mode)
