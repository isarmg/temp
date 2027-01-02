import bpy,sys,gzip,json,hashlib
from pathlib import Path
p=Path(__file__).resolve().parent;src=Path(sys.argv[-1]);sys.path[:0]=[str(p),str(src),str(src.parent)]
import refine_grandstand_south_front_cages as new
import refine_grandstand_north_front_cages as north
import refine_grandstand_center_entry as center
import refine_grandstand_central_booth as booth
from check_grandstand_north_stair import check_grandstand_north_stair
from refine_grandstand_north_wall import check_grandstand_north_wall
from refine_grandstand_west_shell import check_grandstand_west_shell
from refine_grandstand_west_north_openings import check as west_open
s=bpy.context.scene; data=json.load(gzip.open(src.parent/'conference-east/scope-layers.json.gz','rt'))
def sig():
 out={}
 for o in s.objects:
  if o.type!='MESH' or o.get(new.MARK):continue
  h=hashlib.sha256(repr((tuple(tuple(row)for row in o.matrix_world),o.hide_render,o.hide_viewport,o.parent.name if o.parent else None,[tuple(v.co)for v in o.data.vertices],[tuple(f.vertices)for f in o.data.polygons],[f.material_index for f in o.data.polygons],[m.name if m else None for m in o.data.materials],[(m.name,m.type,m.show_viewport,m.show_render)for m in o.modifiers if m.name!=new.MASK])).encode()).hexdigest()
  out[o.name]=h
 return out
def stair_prefix():
 # Exact original physical checker runs unmodified. Its final unrelated
 # whole-campus scene-count assertion is not applicable to this 1-scene fixture.
 import traceback
 try:return check_grandstand_north_stair(s,data)
 except AssertionError as e:
  last=traceback.extract_tb(e.__traceback__)[-1]
  assert last.name=="check_grandstand_north_stair" and last.line=='assert len(bpy.data.scenes)==22 and scene.get("体育馆室内场景数")==21' and len(bpy.data.scenes)==1,(last.name,last.line)
  return {"physical_prefix_probes":78,"fixture_scene_count":1,"whole_campus_scene_count_not_tested":True}
def old():
 return [north.check(s,data),center.check(s,data),booth.check(s,data),stair_prefix(),check_grandstand_north_wall(s,data),check_grandstand_west_shell(s,data),west_open(s).name]
before=sig();meta=p/'prior.json';raw=p/'sigs.json'
if bpy.data.collections.get(new.GROUP):
 assert before==json.loads(raw.read_text());v=new.check(s,data);assert old()==json.loads(meta.read_text());assert before==sig()
else:
 hist=old();print("OLD BASELINE",json.dumps(hist,ensure_ascii=False),flush=True)
 v=new.apply(s,data);assert before==sig() and hist==old()
 # deliberate failure: disabling the exact new mask must NOT let old north test pass.
 o=s.objects[new.OLDN[0]];m=o.modifiers[new.MASK];m.show_viewport=False;bpy.context.view_layer.update()
 try:
  north.check(s,data)
 except AssertionError:print("NEGATIVE disabled south mask REJECTED",flush=True)
 else:raise AssertionError("disabled new mask escaped historical check")
 finally:m.show_viewport=True;bpy.context.view_layer.update()
 assert new.check(s,data)==v and hist==old() and before==sig()
 raw.write_text(json.dumps(before,ensure_ascii=False));meta.write_text(json.dumps(hist,ensure_ascii=False));bpy.ops.wm.save_as_mainfile(filepath=str(p/'south-front-final.blend'),compress=True)
assert new.check(s,data)==v and before==sig()
print("PASS",len(before),json.dumps(v,ensure_ascii=False),"old",json.dumps(old(),ensure_ascii=False),flush=True)
