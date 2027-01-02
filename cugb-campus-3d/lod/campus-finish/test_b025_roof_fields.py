import bpy,sys,json,gzip,hashlib
from pathlib import Path
P=Path(__file__).resolve().parent;Q=P.parent/'campus-recover-0102/stage113-114/cugb-campus-3d'
sys.path[:0]=[str(P),str(Q/'lod/campus-finish'),str(Q/'lod'),str(Q)]
from refine_b025_roof_fields import apply,check,COL
from refine_testing_south_upper_2027 import apply_testing_south_upper_2027,check_testing_south_upper_2027,COL as SOUTH
from refine_testing_nw_2027 import check_testing_nw_2027
from refine_testing_north_end_2027 import check_testing_north_end_2027
from refine_testing_roof_visible import check_testing_roof_visible
from refine_testing_west_return_runs import check_testing_west_return_runs
from refine_testing_west_top_extension import check_testing_west_top_extension
from check_test11_east_upper import check as check_east
from check_teach11_southeast import check_teach11_southeast
L=json.load(gzip.open(Q/'lod/conference-east/scope-layers.json.gz','rt'))
F=json.load(gzip.open(Q/'model/campus-layers.json.gz','rt'))
s=bpy.context.scene
from refine_teach11_southeast import CUTTER,SCOPE
blade=bpy.data.collections[SCOPE].objects[CUTTER]
assert blade.hide_render;blade.hide_set(True);bpy.context.view_layer.update()
def old():
 return dict(nw=check_testing_nw_2027(s,L),north=check_testing_north_end_2027(s,L),roof=check_testing_roof_visible(s,L),west=check_testing_west_return_runs(s,L),westtop=check_testing_west_top_extension(s,L),east=check_east(s),south=check_testing_south_upper_2027(s,L),southeast=check_teach11_southeast(s,F,L))
def sig():
 d={}
 skip=set(bpy.data.collections[COL].objects)if bpy.data.collections.get(COL)else set()
 for o in s.objects:
  if o in skip:continue
  h=hashlib.sha256(repr((o.name,o.type,tuple(tuple(v)for v in o.matrix_world),o.parent.name if o.parent else "",o.hide_render,o.hide_viewport,o.hide_get(),[(m.name,m.type,m.show_render,m.show_viewport)for m in o.modifiers])).encode())
  if o.type=='MESH':
   for v in o.data.vertices:h.update(repr((tuple(v.co),[(g.group,g.weight)for g in v.groups])).encode())
   for p in o.data.polygons:h.update(repr((tuple(p.vertices),p.material_index)).encode())
   h.update(repr([m.name for m in o.data.materials]).encode())
  d[o.name]=h.hexdigest()
 return d
def digest(d):return hashlib.sha256(repr(sorted(d.items())).encode()).hexdigest()
if '--cold' not in sys.argv:
 if not bpy.data.collections.get(SOUTH):print('south applied',apply_testing_south_upper_2027(s,L),flush=True)
 before=sig();historical=old();print('before',json.dumps(historical,ensure_ascii=False),len(before),digest(before),flush=True)
 print('apply',json.dumps(apply(s,L),ensure_ascii=False),flush=True)
 after=sig();assert before==after
 afterold=old();assert historical==afterold
 print('after',json.dumps(afterold,ensure_ascii=False),len(after),digest(after),flush=True)
 bpy.ops.wm.save_as_mainfile(filepath=str(P/'result.blend'),compress=True)
else:
 print('cold',json.dumps(check(s,L),ensure_ascii=False),flush=True)
 d=sig();print('old cold',json.dumps(old(),ensure_ascii=False),len(d),digest(d),flush=True)
