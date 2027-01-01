"""Actual selected B017 fixture, apply and independent readback."""
import os,sys,hashlib,json,gzip,bpy
from pathlib import Path
from array import array
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent),str(HERE.parents[1])]
fallback=os.environ.get('CUGB_TEST_FALLBACK')
if fallback:
 p=Path(fallback);sys.path += [str(p/'lod/campus-finish'),str(p/'lod'),str(p)]
from refine_yifu_west_cap_2027 import apply_yifu_west_cap_2027,check_yifu_west_cap_2027
from check_yifu import check_yifu
from refine_yifu_north_ramp import check_yifu_north_ramp
from refine_yifu_roof_fields import check as check_yifu_roof_fields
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
 print('APPLY',apply_yifu_west_cap_2027(s,layers),flush=True);cache={}
 assert all(sig(s.objects[n],cache)==v for n,v in before.items());print('PRESERVED',len(before),flush=True)
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(Path(args[0]).resolve()),compress=True)
elif mode=='readback':
 print('REOPEN',check_yifu_west_cap_2027(s,layers),flush=True)
 if len(bpy.data.scenes)==1 and '逸夫楼 · 两处南门' not in s:
  parts=[o for o in s.objects if o.get('立面归属')=='B017']
  # Collection append omits scene summary, preserve checks on actual objects.
  s['逸夫楼 · 两处南门']=len(parts)
  print('FIXTURE ONLY scene summary reconstructed from independently appended original B017 marks',len(parts),flush=True)
 print('PREVIOUS_YIFU',check_yifu(s,layers),flush=True)
 print('PREVIOUS_NORTH_RAMP',check_yifu_north_ramp(s,layers),flush=True)
 print('PREVIOUS_ROOF',check_yifu_roof_fields(s),flush=True)
else:raise ValueError(mode)
