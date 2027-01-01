"""Run actual small appended fixture or integrated scene, -- apply PATH or -- readback."""
import sys,hashlib,bpy,gzip,json
from pathlib import Path
from array import array
from mathutils import Vector
HERE=Path(__file__).resolve().parent;sys.path[:0]=[str(HERE),str(HERE.parent),str(HERE.parents[1])]
from refine_east_pair_drying_racks import *
from east_pair_side_courts import check_east_pair_side_courts
from refine_east_pair import GROUP,LANE
s=bpy.context.scene;data=json.load(gzip.open(HERE.parent/'conference-east/scope-layers.json.gz','rt'))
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
 return(o.type,h,str(o.matrix_world),o.parent.name if o.parent else None,o.hide_render,o.hide_viewport,tuple(c.name for c in o.users_collection),tuple((m.name,m.type,m.show_viewport,m.show_render) for m in o.modifiers))
def old_checks():
 print('OLD_SIDE_COURTS',check_east_pair_side_courts(s,data),flush=True)
 route=next(x for x in bpy.data.collections[GROUP].children if x.name.startswith('新东西'));objects=set(route.all_objects)
 a,b=(Vector((*i,0)) for i in LANE);side=(b-a).normalized().cross(Vector((0,0,1)));dg=bpy.context.evaluated_depsgraph_get()
 for r in range(2,19):
  for d in (-1.42,0,1.42):
   p=a.lerp(b,r/20)+side*d;hit,z,_,_,o,_=s.ray_cast(dg,p+Vector((0,0,1.03)),Vector((0,0,-1)),distance=.99)
   assert hit and o in objects,(r,d,o.name if hit else None)
 print('OLD_ROUTE_PAVING_RAYS',51,flush=True)
if mode=='apply':
 cache={};before={o.name:sig(o,cache) for o in s.objects};print('BASE',len(before),flush=True)
 print('APPLY',apply_east_pair_drying_racks(s,s.collection),flush=True)
 cache={};assert len(s.objects)==len(before)+28 and all(sig(s.objects[n],cache)==v for n,v in before.items());print('PRESERVED',len(before),flush=True)
 old_checks()
 if args:bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(Path(args[0]).resolve()),compress=True)
elif mode=='readback':print('REOPEN',check_east_pair_drying_racks(s),flush=True);old_checks()
else:raise ValueError(mode)
