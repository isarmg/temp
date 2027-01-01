import bpy,sys,json,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent));sys.path.insert(1,sys.argv[-1])
import refine_dorm14_rear_ac2025 as r
from refine_dorm14_rear_awnings104 import check as aw
from refine_dorm14_inner_march2026 import check as inner
scene=bpy.context.scene
def sig():
 return {o.name:hashlib.sha256(repr((o.hide_render,o.hide_viewport,tuple(o.location),o.rotation_mode,tuple(o.rotation_euler),tuple(o.rotation_quaternion),tuple(o.scale),tuple(tuple(row)for row in o.matrix_parent_inverse),o.parent.name if o.parent else None,[tuple(v.co)for v in o.data.vertices],[tuple(p.vertices)for p in o.data.polygons],[p.material_index for p in o.data.polygons],[m.name if m else None for m in o.data.materials],[(p.name,p.type)for p in o.modifiers if p.name!=r.MASK])).encode()).hexdigest()for o in scene.objects if o.type=='MESH'and not o.get(r.TAG)}
before=sig();path=Path(__file__).parent/'signatures.json'
if bpy.data.collections.get(r.GROUP):assert before==json.loads(path.read_text());result=r.check(scene);a=aw(scene);i=inner(scene)
else:
 oa=aw(scene);oi=inner(scene);result=r.apply(scene);a=aw(scene);i=inner(scene)
 assert a==oa and all(i[k]==v for k,v in oi.items()if k!='old_physical_bvh')
 assert before==sig();path.write_text(json.dumps(before,ensure_ascii=False));bpy.ops.wm.save_as_mainfile(filepath=str(Path(__file__).parent/'rear-final.blend'),compress=True)
assert before==sig();print('PASS',len(before),'OLD RAW SIGS',json.dumps(result,ensure_ascii=False),'OLD AWNINGS',json.dumps(a,ensure_ascii=False),'OLD INNER',json.dumps(i,ensure_ascii=False),flush=True)
