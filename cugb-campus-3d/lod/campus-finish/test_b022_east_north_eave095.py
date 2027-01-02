import bpy,sys,json,hashlib,gzip
from pathlib import Path
p=Path(__file__).resolve().parent;src=Path(sys.argv[-1]);sys.path.insert(0,str(src))
import refine_b022_east_north_eave095 as r
import staff_library,refine_b022_west_middle,check_canteens
s=bpy.context.scene
# Appended direct links bypass original hidden satellite-overlay collection.
# Remove these nonphysical map overlays from this physical-only fixture.
for o in list(s.objects):
 if o.name.startswith('S2B_'):
  for c in list(o.users_collection):c.objects.unlink(o)
bpy.context.view_layer.update()
data=json.load(gzip.open(src.parent/'conference-east/scope-layers.json.gz'))
def sig():
 return {o.name:hashlib.sha256(repr((o.hide_render,o.hide_viewport,tuple(tuple(x)for x in o.matrix_world),o.parent.name if o.parent else None,[tuple(v.co)for v in o.data.vertices],[tuple(f.vertices)for f in o.data.polygons],[f.material_index for f in o.data.polygons],[m.name if m else None for m in o.data.materials],[(m.name,m.type)for m in o.modifiers])).encode()).hexdigest()for o in s.objects if o.type=='MESH'and not o.get(r.TAG)}
def old():
 return dict(library=staff_library.check(s,data),west=refine_b022_west_middle.check(s),canteens=check_canteens.check_canteens(s,data,cameras=False))
before=sig();f=p/'sigs.json';prior=old();print('prior PASS',prior,flush=True)
if bpy.data.collections.get(r.GROUP):
 assert before==json.loads(f.read_text());v=r.check(s)
else:
 v=r.apply(s);assert prior==old() and before==sig()
 f.write_text(json.dumps(before,ensure_ascii=False));bpy.ops.wm.save_as_mainfile(filepath=str(p/'east-eave-final.blend'),compress=True)
assert r.check(s)==v and before==sig() and prior==old()
print('PASS',len(before),json.dumps(v,ensure_ascii=False),flush=True)
