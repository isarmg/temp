import bpy,sys,json,hashlib
from pathlib import Path
p=Path(__file__).resolve().parent;sys.path.insert(0,sys.argv[-1])
import refine_dorm9_east_south_beam2023 as r
import refine_dorm9_se_lower2025 as se
import refine_dorm9_ne_lower084 as ne
s=bpy.context.scene
def sig():
 return {o.name:hashlib.sha256(repr((o.hide_render,o.hide_viewport,tuple(o.location),tuple(o.rotation_euler),tuple(o.scale),tuple(tuple(x)for x in o.matrix_parent_inverse),o.parent.name if o.parent else None,[tuple(v.co)for v in o.data.vertices],[tuple(f.vertices)for f in o.data.polygons],[f.material_index for f in o.data.polygons],[m.name if m else None for m in o.data.materials],[(m.name,m.type)for m in o.modifiers])).encode()).hexdigest()for o in s.objects if o.type=="MESH"and not o.get(r.TAG)}
before=sig();f=p/'sigs.json'
if bpy.data.collections.get(r.GROUP):
 assert before==json.loads(f.read_text());v=r.check(s);old=se.check(s);oldne=ne.check(s)
else:
 old0=se.check(s);oldne0=ne.check(s);v=r.apply(s);old=se.check(s);oldne=ne.check(s)
 assert before==sig()
 # Extra new nearby geometry may increase a count of safely examined objects;
 # old geometry/physical conditions must be independently checked unchanged.
 for a,b in ((old,old0),(oldne,oldne0)):
  for k in b:
   if a[k]!=b[k]:
    assert k=="local_collision_checks" and a[k]>=b[k],(k,b[k],a[k])
    print("old check count change",k,b[k],a[k],flush=True)
 f.write_text(json.dumps(before,ensure_ascii=False));bpy.ops.wm.save_as_mainfile(filepath=str(p/'beam-final.blend'),compress=True)
assert before==sig();print("PASS",len(before),json.dumps(v,ensure_ascii=False),json.dumps(old,ensure_ascii=False),json.dumps(oldne,ensure_ascii=False),flush=True)
