"""Apply on actual B033 append; independent re-open."""
import os,sys,hashlib,json,gzip,bpy
from pathlib import Path
from array import array
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent),str(HERE.parents[1])]
fallback=os.environ.get('CUGB_TEST_FALLBACK')
if fallback:
 p=Path(fallback);sys.path += [str(p/'lod/campus-finish'),str(p/'lod'),str(p)]
from refine_teach10_roof_edge_2027 import apply_teach10_roof_edge_2027,check_teach10_roof_edge_2027
from check_teach10 import check_teach10
from refine_teach10_north_upper import check_teach10_north_upper
s=bpy.context.scene;mode,path,*args=sys.argv[sys.argv.index('--')+1:];layers=json.load(gzip.open(path))
def sig(o,cache):
 h=''
 if o.type=='MESH':
  h=cache.get(o.data.name)
  if h is None:
   dig=hashlib.sha256()
   for seq,f,m,typ in ((o.data.vertices,'co',3,'f'),(o.data.loops,'vertex_index',1,'i'),(o.data.polygons,'loop_total',1,'i'),(o.data.polygons,'material_index',1,'i')):
    v=array(typ,[0])*(len(seq)*m);seq.foreach_get(f,v);dig.update(v.tobytes())
   h=dig.hexdigest();cache[o.data.name]=h
 return(o.type,h,str(o.matrix_world),o.parent.name if o.parent else None,tuple(c.name for c in o.users_collection),tuple((m.name,m.type,m.show_render,m.show_viewport) for m in o.modifiers),o.hide_render,o.hide_viewport)
if mode=='apply':
 cache={};before={o.name:sig(o,cache) for o in s.objects};print('BASE',len(before),flush=True)
 print('APPLY',apply_teach10_roof_edge_2027(s,layers),flush=True);cache={}
 assert all(sig(s.objects[n],cache)==v for n,v in before.items());print('PRESERVED',len(before),flush=True)
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(Path(args[0]).resolve()),compress=True)
elif mode=='readback':
 print('REOPEN',check_teach10_roof_edge_2027(s,layers),flush=True)
 print('PREVIOUS_WEST',check_teach10(s,layers),flush=True)
 print('PREVIOUS_NORTH',check_teach10_north_upper(s),flush=True)
else:raise ValueError(mode)
