import bpy,sys
from pathlib import Path
from mathutils import Vector
args=sys.argv[sys.argv.index("--")+1:]
with bpy.data.libraries.load(str(Path(args[0]).resolve()),link=False) as (src,dst):
 cols=[n for n in src.collections if ("B023" in n or "会议中心" in n or "采光顶" in n) and not n.startswith("LOD ·")]
 chosen=[n for n in src.objects if "B023" in n or "会议中心" in n or "OSM 校园地表" in n]
 print("COLS",cols,flush=True);print("SELECTED",len(chosen),flush=True)
 dst.collections=cols;dst.objects=chosen
for c in dst.collections:
 if c and c.name not in bpy.context.scene.collection.children:bpy.context.scene.collection.children.link(c)
for o in dst.objects:
 if o and o.name not in bpy.context.scene.objects:bpy.context.scene.collection.objects.link(o)
bpy.context.view_layer.update()
for o in bpy.context.scene.objects:
 if o.type=='MESH' and any(k in o.name for k in ("西南角石材","北楼 · 南翼","西南角西立面","西南角南立面")):
  v=[o.matrix_world@Vector(p)for p in o.bound_box];print("B",o.name,len(o.data.vertices),len(o.data.polygons),[min(q[i]for q in v)for i in range(3)],[max(q[i]for q in v)for i in range(3)],'M', [m.name for m in o.data.materials],flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(Path(args[1]).resolve()))
