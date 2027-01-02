import bpy,sys,json,hashlib
from pathlib import Path
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root));sys.path.insert(0,sys.argv[-1])
import refine_dorm14_northwing_inner_glazing104 as r
s=bpy.context.scene
def signatures():
 return {o.name:hashlib.sha256(repr((o.hide_render,o.hide_viewport,tuple(tuple(row)for row in o.matrix_world),o.parent.name if o.parent else None,[tuple(v.co)for v in o.data.vertices],[tuple(p.vertices)for p in o.data.polygons],[p.material_index for p in o.data.polygons],[m.name if m else None for m in o.data.materials],[(p.name,p.type)for p in o.modifiers if p.name!=r.MASK])).encode()).hexdigest()for o in s.objects if o.type=="MESH" and not o.get(r.TAG)}
p=root/'northwing-sigs.json';before=signatures()
if bpy.data.collections.get(r.GROUP):
 assert before==json.loads(p.read_text());result=r.check(s)
else:
 result=r.apply(s);assert before==signatures();p.write_text(json.dumps(before,ensure_ascii=False));bpy.ops.wm.save_as_mainfile(filepath=str(root/'northwing-final.blend'),compress=True)
assert before==signatures();print("PASS",len(before),"OLD SIGNATURES",json.dumps(result,ensure_ascii=False),flush=True)
