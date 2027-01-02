import bpy,sys
from pathlib import Path
from mathutils import Vector
args=sys.argv[sys.argv.index("--")+1:]
with bpy.data.libraries.load(str(Path(args[0]).resolve()),link=False) as (src,dst):
 chosen=[n for n in src.objects if any(k in n for k in ("学17","B021","w544569993","B027 ·","校北","北界","校园地面","校园底","地面底板","学校地面"))]
 print("SELECTED",len(chosen),flush=True)
 dst.objects=chosen
for o in dst.objects:
 if o:
  bpy.context.scene.collection.objects.link(o)
bpy.context.view_layer.update()
for o in dst.objects:
 if not o or o.type not in ('MESH','CURVE'):continue
 p=[o.matrix_world@Vector(v) for v in o.bound_box];mi=[min(v[i] for v in p) for i in range(3)];ma=[max(v[i] for v in p) for i in range(3)]
 if mi[0]<49. and ma[0]>35 and mi[1]<330 and ma[1]>314.5:
  print(o.name,mi,ma, 'parent',o.parent.name if o.parent else None, 'hidden',o.hide_render,flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(Path(args[1]).resolve()))
