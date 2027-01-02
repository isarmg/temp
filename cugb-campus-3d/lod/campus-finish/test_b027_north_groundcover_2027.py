import bpy,sys,json,hashlib
from pathlib import Path
p=Path(__file__).resolve().parent;src=Path(sys.argv[-1]);sys.path[:0]=[str(p),str(src),str(src.parent)]
import refine_b027_north_groundcover_2027 as r
s=bpy.context.scene
def sig():
 return {o.name:hashlib.sha256(repr((o.hide_render,o.hide_viewport,tuple(tuple(x)for x in o.matrix_world),o.parent.name if o.parent else None,[tuple(v.co)for v in o.data.vertices],[tuple(f.vertices)for f in o.data.polygons],[f.material_index for f in o.data.polygons],[m.name if m else None for m in o.data.materials],[(m.name,m.type,m.show_viewport,m.show_render)for m in o.modifiers])).encode()).hexdigest()for o in s.objects if o.type=='MESH'and not o.get(r.TAG)}
before=sig();f=p/'sigs.json'
if s.collection.children.get(r.GROUP):
 assert before==json.loads(f.read_text());v=r.check(s)
else:
 v=r.apply(s);assert before==sig()
 f.write_text(json.dumps(before,ensure_ascii=False));bpy.ops.wm.save_as_mainfile(filepath=str(p/'groundcover-final.blend'),compress=True)
assert r.check(s)==v and before==sig()
print('PASS',len(before),json.dumps(v,ensure_ascii=False),flush=True)
