import bpy,sys,json,gzip,hashlib
from pathlib import Path
P=Path(__file__).resolve().parent;Q=P.parent/'campus-recover-0102/stage115-117/cugb-campus-3d'
sys.path[:0]=[str(P),str(Q/'lod/campus-finish'),str(Q/'lod'),str(Q)]
from refine_ne_n2_red_wall import apply,check,COL
from refine_ne_west_roof_gable_2027 import apply_ne_west_roof_gable_2027,check_ne_west_roof_gable_2027,COL as GABLE
from check_ne_gate_low_rows import check_rendered_ne_rows
from check_ne_gate_parcel_strip import check_rendered_ne_parcel
L=json.load(gzip.open(Q/'lod/conference-east/scope-layers.json.gz','rt'))
s=bpy.context.scene
def old():return dict(rows=check_rendered_ne_rows(s),parcel=check_rendered_ne_parcel(s,L),gable=check_ne_west_roof_gable_2027(s,L))
def sig():
 d={};skip=set(bpy.data.collections[COL].objects)if bpy.data.collections.get(COL)else set()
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
 if not bpy.data.collections.get(GABLE):apply_ne_west_roof_gable_2027(s,L);bpy.context.view_layer.update()
 before=sig();historical=old();print('before',json.dumps(historical,ensure_ascii=False),len(before),digest(before),flush=True)
 print('apply',json.dumps(apply(s,L),ensure_ascii=False),flush=True)
 after=sig();assert before==after
 afterold=old();assert historical==afterold
 print('after',json.dumps(afterold,ensure_ascii=False),len(after),digest(after),flush=True)
 bpy.ops.wm.save_as_mainfile(filepath=str(P/'result.blend'),compress=True)
else:
 print('cold',json.dumps(check(s,L),ensure_ascii=False),flush=True)
 d=sig();print('old cold',json.dumps(old(),ensure_ascii=False),len(d),digest(d),flush=True)
