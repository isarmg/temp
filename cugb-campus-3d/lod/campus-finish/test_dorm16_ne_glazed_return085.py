import bpy,sys,json,hashlib
from pathlib import Path
p=Path(__file__).resolve().parent;sys.path.insert(0,sys.argv[-1])
import refine_dorm16_ne_glazed_return085 as r
import check_dorm16_north as prior
s=bpy.context.scene
def sig():
 return {o.name:hashlib.sha256(repr((o.hide_render,o.hide_viewport,tuple(tuple(x)for x in o.matrix_world),o.parent.name if o.parent else None,[tuple(v.co)for v in o.data.vertices],[tuple(f.vertices)for f in o.data.polygons],[f.material_index for f in o.data.polygons],[m.name if m else None for m in o.data.materials],[(m.name,m.type)for m in o.modifiers if m.name!=r.MASK])).encode()).hexdigest()for o in s.objects if o.type=="MESH"and not o.get(r.TAG)}
before=sig();f=p/'sigs.json'
if bpy.data.collections.get(r.GROUP):
 assert before==json.loads(f.read_text());v=r.check(s);prior.check(s)
else:
 prior.check(s);v=r.apply(s);prior.check(s);assert before==sig()
 f.write_text(json.dumps(before,ensure_ascii=False));bpy.ops.wm.save_as_mainfile(filepath=str(p/'neglazing-final.blend'),compress=True)
_,_,o,_,_=r.source(s);m=o.modifiers[r.MASK]
try:
 m.show_viewport=False;m.show_render=False;bpy.context.view_layer.update()
 ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data;assert r.faces(ev,ev.polygons)==r.faces(o.data,o.data.polygons);rest=len(ev.polygons)
finally:m.show_viewport=True;m.show_render=True;bpy.context.view_layer.update()
assert r.check(s)==v and before==sig();print("RESTORED",rest,"PASS",len(before),json.dumps(v,ensure_ascii=False),flush=True)
