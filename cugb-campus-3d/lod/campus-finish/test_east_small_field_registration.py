"""Actual small-field mesh apply / independent readback."""
import hashlib,gzip,json,sys,os,bpy
from pathlib import Path
from array import array
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent),str(HERE.parents[1])]
fallback=os.environ.get('CUGB_TEST_FALLBACK')
if fallback:
 p=Path(fallback);sys.path += [str(p/'lod/campus-finish'),str(p/'lod'),str(p)]
from refine_east_small_field_registration import COL,OLD_COL,apply_east_small_field_registration,check_east_small_field_registration
from refine_east_small_field import check_east_small_field
from refine_east_main_football import check_east_main_football
from refine_east_north_basketball import check_east_north_basketball
s=bpy.context.scene;mode,path,*args=sys.argv[sys.argv.index('--')+1:];layers=json.load(gzip.open(path))
def sig(o,cache):
 h=''
 if o.type=='MESH':
  h=cache.get(o.data.name)
  if h is None:
   dig=hashlib.sha256()
   for seq,field,mul,typ in ((o.data.vertices,'co',3,'f'),(o.data.loops,'vertex_index',1,'i'),(o.data.polygons,'loop_total',1,'i'),(o.data.polygons,'material_index',1,'i')):
    t=array(typ,[0])*(len(seq)*mul);seq.foreach_get(field,t);dig.update(t.tobytes())
   h=dig.hexdigest();cache[o.data.name]=h
 return(o.type,h,str(o.matrix_world),o.parent.name if o.parent else None,tuple(c.name for c in o.users_collection),tuple((m.name,m.type,m.show_render,m.show_viewport) for m in o.modifiers),o.hide_render,o.hide_viewport)
if mode=='apply':
 old={o.name for o in bpy.data.collections[OLD_COL].objects};cache={};before={o.name:sig(o,cache) for o in s.objects}
 parent=bpy.data.collections['04 · 道路、运动场与广场']
 print('BASE',len(before),flush=True);print('APPLY',apply_east_small_field_registration(s,parent,layers),flush=True)
 cache={}
 for n,v in before.items():
  now=sig(s.objects[n],cache)
  if n in old:assert now[:-2]==v[:-2] and now[-2:]==(True,True),(n,now,v)
  else:assert now==v,n
 print('PRESERVED',len(before)-len(old),'all original signatures;',len(old),'old geometry signature unchanged archive visibility only',flush=True)
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(Path(args[0]).resolve()),compress=True)
elif mode=='readback':
 print('REOPEN',check_east_small_field_registration(s,layers),flush=True)
 print('PRIOR_SMALL_ARCHIVE',check_east_small_field(s,layers),flush=True)
 print('PRIOR_MAIN',check_east_main_football(s,layers),flush=True)
 print('PRIOR_BASKETBALL',check_east_north_basketball(s,layers),flush=True)
else:raise ValueError(mode)
