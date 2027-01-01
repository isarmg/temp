import bpy,sys,json,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent));sys.path.insert(1,str(Path(__file__).parent.parent/'thirtieth'));sys.path.insert(2,sys.argv[-1])
import refine_dorm9_south_walk113 as r
from refine_dorm9_southwest_lawn113 import check as old_lawn
scene=bpy.context.scene
def sig():
 return {o.name:hashlib.sha256(repr((o.hide_render,o.hide_viewport,tuple(o.location),o.rotation_mode,tuple(o.rotation_euler),tuple(o.rotation_quaternion),tuple(o.scale),tuple(tuple(row)for row in o.matrix_parent_inverse),o.parent.name if o.parent else None,[tuple(v.co)for v in o.data.vertices],[tuple(p.vertices)for p in o.data.polygons],[p.material_index for p in o.data.polygons],[m.name if m else None for m in o.data.materials],[(p.name,p.type)for p in o.modifiers])).encode()).hexdigest()for o in scene.objects if o.type=='MESH' and not o.get(r.TAG)}
before=sig();path=Path(__file__).parent/'signatures.json'
if bpy.data.collections.get(r.GROUP):assert before==json.loads(path.read_text());result=r.check(scene);old=old_lawn(scene)
else:
 first=old_lawn(scene);result=r.apply(scene);old=old_lawn(scene)
 assert all(old[k]==v for k,v in first.items()if k!='physical_collision_zero')
 assert before==sig();path.write_text(json.dumps(before,ensure_ascii=False));bpy.ops.wm.save_as_mainfile(filepath=str(Path(__file__).parent/'walk-final.blend'),compress=True)
assert before==sig();print('PASS',len(before),'OLD SIGS',json.dumps(result,ensure_ascii=False),'OLD B024 LAWN',json.dumps(old,ensure_ascii=False),flush=True)
