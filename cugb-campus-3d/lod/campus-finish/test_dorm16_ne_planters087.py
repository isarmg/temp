import bpy,sys,json,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent));sys.path.insert(1,sys.argv[-1])
import refine_dorm16_ne_planters087 as r
sys.path.insert(0,str(Path(__file__).parent/"compat"))
import refine_yaolan_sw_display as screen
scene=bpy.context.scene
# Actual exact pre-existing screen objects were selectively appended earlier.
# Restore their exact collection link in the local fixture only, no edits to
# original object meshes/materials/transforms. Full Campus already has it.
if not bpy.data.collections.get(screen.COL):
 c=bpy.data.collections.new(screen.COL);scene.collection.children.link(c);c["依据"]=screen.SRC
 for name in screen.NAMES:
  assert name in scene.objects
  c.objects.link(scene.objects[name])
assert {o.name for o in bpy.data.collections[screen.COL].objects}==set(screen.NAMES)
def sig():
 return {o.name:hashlib.sha256(repr((o.hide_render,o.hide_viewport,tuple(o.location),o.rotation_mode,tuple(o.rotation_euler),tuple(o.rotation_quaternion),tuple(o.scale),tuple(tuple(row)for row in o.matrix_parent_inverse),o.parent.name if o.parent else None,[tuple(v.co)for v in o.data.vertices],[tuple(p.vertices)for p in o.data.polygons],[p.material_index for p in o.data.polygons],[m.name if m else None for m in o.data.materials],[(p.name,p.type)for p in o.modifiers])).encode()).hexdigest() for o in scene.objects if o.type=='MESH' and not o.get(r.TAG)}
before=sig();path=Path(__file__).parent/'planters-compat-signatures.json'
if bpy.data.collections.get(r.GROUP):assert before==json.loads(path.read_text());result=r.check(scene);legacy=screen.check(scene)
else:
 old=len(r.old_east_check(scene).objects);screen_before=screen.check(scene);result=r.apply(scene);legacy=screen.check(scene);assert result['old_east_parts']==old and all(legacy[k]==v for k,v in screen_before.items()if k!='nearby_old_bvh_pairs');assert before==sig();path.write_text(json.dumps(before,ensure_ascii=False));bpy.ops.wm.save_as_mainfile(filepath=str(Path(__file__).parent/'planters-compat-final.blend'),compress=True)
assert sig()==before;print('PASS',len(before),'OLD SIGS',json.dumps(result,ensure_ascii=False),'LEGACY SCREEN',json.dumps(legacy,ensure_ascii=False),flush=True)
