import bpy,sys,json,hashlib
from pathlib import Path
p=Path(__file__).resolve().parent;src=Path(sys.argv[-1]);sys.path.insert(0,str(src))
import refine_gym_southeast_stair_maker as r
import check_gym_northeast_stair as ne,refine_gym_west_roof
s=bpy.context.scene
def sig():
 old=[s.objects[n]for n in r.LEGACY];flags=[o.hide_viewport for o in old]
 try:
  for o in old:o.hide_viewport=False
  bpy.context.view_layer.update()
  return {o.name:hashlib.sha256(repr((False if o.name in r.LEGACY else o.hide_render,False if o.name in r.LEGACY else o.hide_viewport,tuple(tuple(x)for x in o.matrix_world),o.parent.name if o.parent else None,[tuple(v.co)for v in o.data.vertices],[tuple(f.vertices)for f in o.data.polygons],[f.material_index for f in o.data.polygons],[m.name if m else None for m in o.data.materials],[(m.name,m.type)for m in o.modifiers if m.name!=r.MASK])).encode()).hexdigest()for o in s.objects if o.type=='MESH'and not o.get(r.TAG)}
 finally:
  for o,f in zip(old,flags):o.hide_viewport=f
  bpy.context.view_layer.update()
def old():
 return {'ne':ne.check_gym_northeast_stair(s),'roof':refine_gym_west_roof.check(s)}
def old_se():
 # Historical objects restored and raw window faces exactly restored.
 assert all(not s.objects[n].hide_render and not s.objects[n].hide_viewport for n in r.LEGACY)
 for n in r.WINDOWS:
  o=s.objects[n];m=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data;assert len(m.vertices)==len(o.data.vertices) and len(m.polygons)==len(o.data.polygons)
  assert [tuple(v.co)for v in m.vertices]==[tuple(v.co)for v in o.data.vertices]
  assert [tuple(q.vertices)for q in m.polygons]==[tuple(q.vertices)for q in o.data.polygons]
before=sig();f=p/'sigs.json';prior=old();print('prior PASS',prior,flush=True)
if bpy.data.collections.get(r.GROUP):
 assert before==json.loads(f.read_text());v=r.check(s)
else:
 old_se();v=r.apply(s);assert old()==prior and before==sig()
 f.write_text(json.dumps(before,ensure_ascii=False));bpy.ops.wm.save_as_mainfile(filepath=str(p/'se-stair-final.blend'),compress=True)
r.set_active(s,False)
try:
 old_se();assert before==sig() and old()==prior
finally:r.set_active(s,True)
assert r.check(s)==v and before==sig() and old()==prior
print('PASS',len(before),json.dumps(v,ensure_ascii=False),flush=True)
