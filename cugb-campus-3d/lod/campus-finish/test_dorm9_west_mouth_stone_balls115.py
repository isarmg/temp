import bpy,sys,json,hashlib
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).parent));sys.path.insert(1,sys.argv[-1])
import refine_dorm9_west_mouth_stone_balls115 as r
scene=bpy.context.scene
def sig():
 return {o.name:hashlib.sha256(repr((o.hide_render,o.hide_viewport,tuple(o.location),o.rotation_mode,tuple(o.rotation_euler),tuple(o.rotation_quaternion),tuple(o.scale),tuple(tuple(row)for row in o.matrix_parent_inverse),o.parent.name if o.parent else None,[tuple(v.co)for v in o.data.vertices],[tuple(p.vertices)for p in o.data.polygons],[p.material_index for p in o.data.polygons],[m.name if m else None for m in o.data.materials],[(p.name,p.type)for p in o.modifiers])).encode()).hexdigest() for o in scene.objects if o.type=='MESH' and not o.get(r.TAG)}
before=sig();path=Path(__file__).parent/'ball-signatures.json'
if bpy.data.collections.get(r.GROUP):assert before==json.loads(path.read_text());result=r.check(scene)
else:
 result=r.apply(scene);assert before==sig();path.write_text(json.dumps(before,ensure_ascii=False));bpy.ops.wm.save_as_mainfile(filepath=str(Path(__file__).parent/'balls-final.blend'),compress=True)
with r.legacy_clearance_view(scene):
 assert all(scene.objects[n].hide_render for n in r.names()) and sig()==before
 assert not scene.objects[r.APRON].hide_render
assert all(not scene.objects[n].hide_render for n in r.names()) and sig()==before
print('PASS',len(before),'OLD SIGS',json.dumps(result,ensure_ascii=False),'legacy scope hides exact three then restores',flush=True)
