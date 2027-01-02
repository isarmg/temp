import bpy,sys,json,gzip,hashlib
from pathlib import Path
P=Path(__file__).resolve().parent;Q=P.parent/'campus-recover-0102/remote-queue112/cugb-campus-3d'
sys.path[:0]=[str(P),str(Q/'lod/campus-finish'),str(Q/'lod'),str(Q)]
from refine_b007_second_north_band import COL,apply,check
from check_teaching_1 import check as check_teach_1
from check_teaching_corners import check_teaching_corners
from check_teach1_west import check_teach1_west
from refine_b007_north_recess import check_b007_north_recess
from refine_b007_north_top import check_b007_north_top
from refine_b007_nw_wing import check_b007_nw_wing
from refine_b007_ne_wing import check_b007_ne_wing
L=json.load(gzip.open(Q/'lod/conference-east/scope-layers.json.gz','rt'))
s=bpy.context.scene
def oldchecks():
 return {"south":check_teach_1(s),"east":check_teaching_corners(s,L),"west":check_teach1_west(s,L),"recess":check_b007_north_recess(s,L),"top":check_b007_north_top(s,L),"nw":check_b007_nw_wing(s,L),"ne":check_b007_ne_wing(s,L)}
def signatures():
 d={}
 objs=set(bpy.data.collections[COL].objects) if bpy.data.collections.get(COL) else set()
 for o in s.objects:
  if o in objs:continue
  h=hashlib.sha256(repr((o.name,o.type,tuple(tuple(v)for v in o.matrix_world),o.parent.name if o.parent else "",o.hide_render,o.hide_viewport,o.hide_get(),[(m.name,m.type,m.show_render,m.show_viewport)for m in o.modifiers])).encode())
  if o.type=='MESH':
   for v in o.data.vertices:h.update(repr((tuple(v.co),[(g.group,g.weight)for g in v.groups])).encode())
   for p in o.data.polygons:h.update(repr((tuple(p.vertices),p.material_index)).encode())
   h.update(repr([m.name for m in o.data.materials]).encode())
  d[o.name]=h.hexdigest()
 return d
def sigstr(d):return hashlib.sha256(repr(sorted(d.items())).encode()).hexdigest()
if '--cold' not in sys.argv:
 before=signatures();old=oldchecks();print('before',json.dumps(old,ensure_ascii=False),len(before),sigstr(before),flush=True)
 print('apply',json.dumps(apply(s,s.collection,L),ensure_ascii=False),flush=True)
 after=signatures();assert before==after
 now=oldchecks();assert now==old
 print('after',json.dumps(now,ensure_ascii=False),len(after),sigstr(after),flush=True)
 bpy.ops.wm.save_as_mainfile(filepath=str(P/'result.blend'),compress=True)
else:
 print('cold',json.dumps(check(s,L),ensure_ascii=False),flush=True)
 d=signatures();print('old cold',json.dumps(oldchecks(),ensure_ascii=False),len(d),sigstr(d),flush=True)
