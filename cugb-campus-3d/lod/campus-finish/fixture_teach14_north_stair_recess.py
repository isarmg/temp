import bpy,sys
from pathlib import Path
from mathutils import Vector
args=sys.argv[sys.argv.index("--")+1:]
with bpy.data.libraries.load(str(Path(args[0]).resolve()),link=False) as (src,dst):
 cols=[n for n in src.collections if "B105" in n or "教14楼" in n]
 print("COLS",cols,flush=True)
 chosen=[n for n in src.objects if "B105" in n or "教14楼" in n or "OSM 校园地表" in n or "w437731463" in n or "w437731462" in n]
 print("SELECTED",len(chosen),flush=True)
 dst.collections=cols;dst.objects=chosen
for c in dst.collections:
 if c and c.name not in bpy.context.scene.collection.children:bpy.context.scene.collection.children.link(c)
for o in dst.objects:
 if o and o.name not in bpy.context.scene.objects:bpy.context.scene.collection.objects.link(o)
bpy.context.view_layer.update()
for o in bpy.context.scene.objects:
 if o.type=='MESH' and any(k in o.name for k in ('梯窗','上层','玄灰石墙','北端','分板','阴缝')):
  v=[o.matrix_world@Vector(p)for p in o.bound_box];print("B",o.name,len(o.data.vertices),len(o.data.polygons),[min(q[i]for q in v)for i in range(3)],[max(q[i]for q in v)for i in range(3)],'M', [m.name for m in o.data.materials],flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(Path(args[1]).resolve()))
