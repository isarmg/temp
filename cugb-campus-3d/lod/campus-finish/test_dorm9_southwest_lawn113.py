import bpy,sys,json,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent));sys.path.insert(1,sys.argv[-1])
import refine_dorm9_southwest_lawn113 as r
from refine_dorm9_west_mouth_stone_balls115 import check as old_balls
from refine_dorm10_se_lawn113 import check as old_lawn
scene=bpy.context.scene
# Old selective-append fixture flattened these four objects.
if not bpy.data.collections.get(r.OLD):
 c=bpy.data.collections.new(r.OLD);scene.collection.children.link(c)
 for q in ("石边","低栅条","下横档","上横档"):c.objects.link(scene.objects[r.OLD+" · "+q])
def sig():
 return {o.name:hashlib.sha256(repr((o.hide_render,o.hide_viewport,tuple(o.location),o.rotation_mode,tuple(o.rotation_euler),tuple(o.rotation_quaternion),tuple(o.scale),tuple(tuple(row)for row in o.matrix_parent_inverse),o.parent.name if o.parent else None,[tuple(v.co)for v in o.data.vertices],[tuple(p.vertices)for p in o.data.polygons],[p.material_index for p in o.data.polygons],[m.name if m else None for m in o.data.materials],[(p.name,p.type)for p in o.modifiers])).encode()).hexdigest() for o in scene.objects if o.type=='MESH' and not o.get(r.TAG)}
before=sig();path=Path(__file__).parent/'signatures.json'
if bpy.data.collections.get(r.GROUP):
 assert before==json.loads(path.read_text());result=r.check(scene);balls=old_balls(scene);lawn=old_lawn(scene)
else:
 ob=old_balls(scene);ol=old_lawn(scene);result=r.apply(scene);balls=old_balls(scene);lawn=old_lawn(scene)
 assert all(balls[k]==v for k,v in ob.items()if 'collision' not in k);assert all(lawn[k]==v for k,v in ol.items()if 'collision' not in k)
 assert before==sig();path.write_text(json.dumps(before,ensure_ascii=False));bpy.ops.wm.save_as_mainfile(filepath=str(Path(__file__).parent/'lawn-final.blend'),compress=True)
assert before==sig();print('PASS',len(before),'OLD SIGS',json.dumps(result,ensure_ascii=False),'OLD BALLS',json.dumps(balls,ensure_ascii=False),'OLD SE LAWN',json.dumps(lawn,ensure_ascii=False),flush=True)
