import bpy,gzip,json,hashlib,sys,os
from pathlib import Path
p=Path(__file__).resolve().parent;s=Path(os.environ["CUGB_CAMPUS_SOURCE"])
sys.path[:0]=[str(p),str(s),str(s.parent),str(s.parent.parent)]
import refine_b032_roof_projection as m
layers=json.load(gzip.open(s.parent/"conference-east/scope-layers.json.gz","rt"))
scene=bpy.context.scene
def sig(o):
 h=hashlib.sha256(str((o.name,tuple(tuple(r) for r in o.matrix_world),o.hide_render,o.hide_viewport)).encode())
 if o.type=="MESH":
  for v in o.data.vertices:h.update(str(tuple(v.co)).encode())
  for f in o.data.polygons:h.update(str(tuple(f.vertices)).encode())
 return h.hexdigest()
if not bpy.data.collections.get(m.COL):
 before={o.name:sig(o) for o in scene.objects}
 print("APPLY",m.apply_b032_roof_projection(scene,None,layers),flush=True)
 assert len(scene.objects)==len(before)+1 and before=={k:sig(scene.objects[k]) for k in before}
 print("UNCHANGED",len(before),flush=True)
print("CHECK",m.check_b032_roof_projection(scene,layers),flush=True)
print("PASS",len(scene.objects),flush=True)
if os.environ.get("CUGB_ROOF_OUT"):bpy.ops.wm.save_as_mainfile(filepath=os.environ["CUGB_ROOF_OUT"])
