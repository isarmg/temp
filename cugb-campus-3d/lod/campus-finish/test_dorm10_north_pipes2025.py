import bpy,sys,json,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent));sys.path.insert(1,sys.argv[-1])
sys.path.insert(2,str(Path(__file__).parent.parent/"twentythird"))
import refine_dorm10_north_pipes2025 as r
scene=bpy.context.scene
def sig():
 return {o.name:hashlib.sha256(repr((o.hide_render,o.hide_viewport,tuple(o.location),o.rotation_mode,tuple(o.rotation_euler),tuple(o.rotation_quaternion),tuple(o.scale),tuple(tuple(row)for row in o.matrix_parent_inverse),o.parent.name if o.parent else None,[tuple(v.co)for v in o.data.vertices],[tuple(p.vertices)for p in o.data.polygons],[p.material_index for p in o.data.polygons],[m.name if m else None for m in o.data.materials],[(p.name,p.type)for p in o.modifiers])).encode()).hexdigest() for o in scene.objects if o.type=='MESH' and not o.get(r.TAG)}
before=sig();path=Path(__file__).parent/'pipe-signatures.json'
if bpy.data.collections.get(r.GROUP):assert before==json.loads(path.read_text());result=r.check(scene)
else:
 old=r.old_belt_check(scene);result=r.apply(scene);assert all(result['old_belt'][k]==v for k,v in old.items() if k!='old_physical_bvh') and result['old_belt']['old_physical_bvh']>=old['old_physical_bvh'];assert before==sig();path.write_text(json.dumps(before,ensure_ascii=False));bpy.ops.wm.save_as_mainfile(filepath=str(Path(__file__).parent/'pipes-final.blend'),compress=True)
assert sig()==before;print('PASS',len(before),'OLD SIGS',json.dumps(result,ensure_ascii=False),flush=True)
