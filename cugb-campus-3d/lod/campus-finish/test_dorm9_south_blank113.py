import bpy,sys,json,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent));sys.path.insert(1,sys.argv[-1])
import refine_dorm9_south_blank113 as r
scene=bpy.context.scene
def sig():
 return {o.name:hashlib.sha256(repr((o.hide_render,o.hide_viewport,tuple(o.location),o.rotation_mode,tuple(o.rotation_euler),tuple(o.rotation_quaternion),tuple(o.scale),tuple(tuple(row)for row in o.matrix_parent_inverse),o.parent.name if o.parent else None,[tuple(v.co)for v in o.data.vertices],[tuple(p.vertices)for p in o.data.polygons],[p.material_index for p in o.data.polygons],[m.name if m else None for m in o.data.materials],[(p.name,p.type)for p in o.modifiers if p.name!=r.MASK],[(g.name,[v.index for v in o.data.vertices if any(w.group==g.index and w.weight>.5 for w in v.groups)])for g in o.vertex_groups if g.name!=r.MASK])).encode()).hexdigest() for o in scene.objects if o.type=='MESH'}
before=sig();path=Path(__file__).parent/'blank-signatures.json'
if bpy.data.collections.get(r.GROUP):assert before==json.loads(path.read_text());result=r.check(scene)
else:
 old=r.plaque_check(scene);result=r.apply(scene);assert result['old_plaque']==old;assert before==sig();path.write_text(json.dumps(before,ensure_ascii=False));bpy.ops.wm.save_as_mainfile(filepath=str(Path(__file__).parent/'blank-final.blend'),compress=True)
assert sig()==before;print('PASS',len(before),'OLD SIGS',json.dumps(result,ensure_ascii=False),flush=True)
