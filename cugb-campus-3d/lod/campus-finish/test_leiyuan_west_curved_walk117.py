import bpy,sys,json,hashlib
from pathlib import Path
p=Path(__file__).resolve().parent;sys.path.insert(0,sys.argv[-1])
import refine_leiyuan_west_curved_walk117 as r
import refine_leiyuan_blue_pavilion_2023 as blue
import refine_leiyuan_flowerbed_2026 as flower
s=bpy.context.scene
def sig():
 return {o.name:hashlib.sha256(repr((o.hide_render,o.hide_viewport,tuple(tuple(x)for x in o.matrix_world),o.parent.name if o.parent else None,[tuple(v.co)for v in o.data.vertices],[tuple(f.vertices)for f in o.data.polygons],[f.material_index for f in o.data.polygons],[m.name if m else None for m in o.data.materials],[(m.name,m.type)for m in o.modifiers])).encode()).hexdigest()for o in s.objects if o.type=="MESH"and not o.get(r.TAG)}
before=sig();f=p/'sigs.json'
if bpy.data.collections.get(r.GROUP):
 assert before==json.loads(f.read_text());v=r.check(s);b=blue.check(s);a=flower.check(s)
else:
 b0=blue.check(s);a0=flower.check(s);v=r.apply(s);b=blue.check(s);a=flower.check(s);assert b==b0 and a==a0 and before==sig()
 f.write_text(json.dumps(before,ensure_ascii=False));bpy.ops.wm.save_as_mainfile(filepath=str(p/'westwalk-final.blend'),compress=True)
assert before==sig();print("PASS",len(before),json.dumps(v,ensure_ascii=False),json.dumps(b,ensure_ascii=False),json.dumps(a,ensure_ascii=False),flush=True)
