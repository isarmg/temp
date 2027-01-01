import bpy,sys,json,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent));sys.path.insert(1,sys.argv[-1])
import refine_dorm14_north_mid096 as r
scene=bpy.context.scene
def sig():
 return {o.name:hashlib.sha256(repr((o.hide_render,o.hide_viewport,tuple(o.location),o.rotation_mode,tuple(o.rotation_euler),tuple(o.rotation_quaternion),tuple(o.scale),tuple(tuple(row)for row in o.matrix_parent_inverse),o.parent.name if o.parent else None,[tuple(v.co)for v in o.data.vertices],[tuple(p.vertices)for p in o.data.polygons],[p.material_index for p in o.data.polygons],[m.name if m else None for m in o.data.materials],[(p.name,p.type)for p in o.modifiers])).encode()).hexdigest() for o in scene.objects if o.type=='MESH' and not o.get(r.TAG)}
before=sig();path=Path(__file__).parent/'mid-signatures.json'
if bpy.data.collections.get(r.GROUP):assert before==json.loads(path.read_text());result=r.check(scene)
else:
 old=r.old_verify(scene,bpy.data.collections[r.COL]);result=r.apply(scene);assert result['legacy_north']==old;assert before==sig();path.write_text(json.dumps(before,ensure_ascii=False));bpy.ops.wm.save_as_mainfile(filepath=str(Path(__file__).parent/'mid-final.blend'),compress=True)
assert sig()==before;print('PASS',len(before),'OLD SIGS',json.dumps(result,ensure_ascii=False),flush=True)
