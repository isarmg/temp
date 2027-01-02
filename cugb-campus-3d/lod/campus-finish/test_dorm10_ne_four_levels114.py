import bpy,sys,json,hashlib
from pathlib import Path
p=Path(__file__).resolve().parent
sys.path.insert(0,sys.argv[-1])
import refine_dorm10_ne_four_levels114 as r
import refine_dorm10_north_blank114 as old
s=bpy.context.scene
def sig():
 return {o.name:hashlib.sha256(repr((o.hide_render,tuple(tuple(x)for x in o.matrix_world),o.parent.name if o.parent else None,[tuple(v.co)for v in o.data.vertices],[tuple(f.vertices)for f in o.data.polygons],[f.material_index for f in o.data.polygons],[m.name if m else None for m in o.data.materials],[(m.name,m.type)for m in o.modifiers if m.name!=r.MASK])).encode()).hexdigest() for o in s.objects if o.type=="MESH"and not o.get(r.TAG)}
before=sig();f=p/'sigs.json'
if bpy.data.collections.get(r.GROUP):
 assert before==json.loads(f.read_text());v=r.check(s);prev=old.check(s)
else:
 prev0=old.check(s);v=r.apply(s);prev=old.check(s);assert before==sig() and prev==prev0
 f.write_text(json.dumps(before,ensure_ascii=False));bpy.ops.wm.save_as_mainfile(filepath=str(p/'fourlevels-final.blend'),compress=True)
# Disable the entire new mask set and compare every surviving face with the
# raw pre-correction mesh, subtracting only the independent old first-bay mask.
mods=[]
try:
 for name in r.spec(s):
  o=s.objects[name];m=o.modifiers[r.MASK];mods.append((m,m.show_viewport,m.show_render));m.show_viewport=False;m.show_render=False
 bpy.context.view_layer.update()
 dg=bpy.context.evaluated_depsgraph_get();rest=0
 for name in r.spec(s):
  o=s.objects[name];oldvg=o.vertex_groups.get(r.OLD_MASK);removed=set()
  if oldvg:removed={v.index for v in o.data.vertices if any(g.group==oldvg.index and g.weight>.5 for g in v.groups)}
  expected=sorted(r.face_sig(o.data,f)for f in o.data.polygons if not any(v in removed for v in f.vertices))
  ev=o.evaluated_get(dg).data;assert sorted(r.face_sig(ev,f)for f in ev.polygons)==expected
  rest+=len(expected)
finally:
 for m,a,b in mods:m.show_viewport=a;m.show_render=b
 bpy.context.view_layer.update()
assert r.check(s)==v
assert before==sig();print("RESTORED LEGACY EVAL FACES",rest)
print("PASS",len(before),"OLD SIGNATURES",json.dumps(v,ensure_ascii=False),json.dumps(prev,ensure_ascii=False),flush=True)
