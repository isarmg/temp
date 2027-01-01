"""Apply and independent readback on actual seven-root append."""
import os,sys,hashlib,json,gzip,bpy
from pathlib import Path
from array import array
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent),str(HERE.parents[1])]
fallback=os.environ.get('CUGB_TEST_FALLBACK')
if fallback:
 p=Path(fallback);sys.path += [str(p/'lod/campus-finish'),str(p/'lod'),str(p)]
from refine_b100_gable_2027 import apply_b100_gable_2027,check_b100_gable_2027,MASK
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
 return(o.type,h,str(o.matrix_world),o.parent.name if o.parent else None,tuple(c.name for c in o.users_collection),o.hide_render,o.hide_viewport,tuple((m.name,m.type,m.show_render,m.show_viewport) for m in o.modifiers))
if mode=='apply':
 cache={};before={o.name:sig(o,cache) for o in s.objects};old,=[o for o in s.objects if o.get('档案编号')=='B100'];print('BASE',len(before),flush=True)
 print('APPLY',apply_b100_gable_2027(s,layers),flush=True);cache={}
 for n,v in before.items():
  now=sig(s.objects[n],cache)
  if n==old.name:assert now[:-1]==v[:-1] and now[-1][:-1]==v[-1] and now[-1][-1][0]==MASK
  else:assert now==v,n
 print('PRESERVED',len(before)-1,'all signatures; one old root raw geometry unchanged with reversible mask',flush=True)
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(Path(args[0]).resolve()),compress=True)
elif mode=='readback':
 print('REOPEN',check_b100_gable_2027(s,layers),flush=True)
else:raise ValueError(mode)
