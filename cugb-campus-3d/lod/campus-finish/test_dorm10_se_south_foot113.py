import bpy,sys,json,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent));sys.path.insert(1,sys.argv[-1])
import refine_dorm10_se_south_foot113 as r
from refine_dorm10_se_lawn113 import check as lawn
from refine_dorm10_east_planters113 import check as planter
scene=bpy.context.scene
def sig():
 return {o.name:hashlib.sha256(repr((o.hide_render,o.hide_viewport,tuple(o.location),o.rotation_mode,tuple(o.rotation_euler),tuple(o.rotation_quaternion),tuple(o.scale),tuple(tuple(row)for row in o.matrix_parent_inverse),o.parent.name if o.parent else None,[tuple(v.co)for v in o.data.vertices],[tuple(p.vertices)for p in o.data.polygons],[p.material_index for p in o.data.polygons],[m.name if m else None for m in o.data.materials],[(p.name,p.type)for p in o.modifiers])).encode()).hexdigest()for o in scene.objects if o.type=='MESH'and not o.get(r.TAG)}
before=sig();path=Path(__file__).parent/'signatures.json'
if bpy.data.collections.get(r.GROUP):assert before==json.loads(path.read_text());result=r.check(scene);old=lawn(scene);p=planter(scene)
else:
 old0=lawn(scene);p0=planter(scene);result=r.apply(scene);old=lawn(scene);p=planter(scene)
 assert all(old[k]==v for k,v in old0.items()if 'bvh'not in k);assert all(p[k]==v for k,v in p0.items()if 'collision'not in k)
 assert before==sig();path.write_text(json.dumps(before,ensure_ascii=False));bpy.ops.wm.save_as_mainfile(filepath=str(Path(__file__).parent/'foot-final.blend'),compress=True)
assert before==sig();print('PASS',len(before),'OLD SIGS',json.dumps(result,ensure_ascii=False),'OLD LAWN',json.dumps(old,ensure_ascii=False),'OLD PLANTER',json.dumps(p,ensure_ascii=False),flush=True)
