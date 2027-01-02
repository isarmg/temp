import bpy,sys
from pathlib import Path
from mathutils import Vector
a=sys.argv[sys.argv.index("--")+1:]
with bpy.data.libraries.load(str(Path(a[0]).resolve()),link=False) as (src,dst):
 cols=[n for n in src.collections if any(x in n for x in ("B064","B059","东1、东2楼","学1楼","学2楼","东1东2","东1楼","东2楼"))]
 chosen=[n for n in src.objects if any(x in n for x in ("B064","B059","东1、东2楼","学1楼","学2楼","东1东2","东1楼","东2楼","新通道","OSM 校园地表","中北路","w136728280"))]
 print("COLS",cols,flush=True);print("SELECTED",len(chosen),flush=True)
 dst.collections=cols;dst.objects=chosen
for c in dst.collections:
 if c and c.name not in bpy.context.scene.collection.children:bpy.context.scene.collection.children.link(c)
for o in dst.objects:
 if o and o.name not in bpy.context.scene.objects:bpy.context.scene.collection.objects.link(o)
bpy.context.view_layer.update()
for o in bpy.context.scene.objects:
 if o.type=="MESH" and ("转角 · 暖红面砖" in o.name or o.get("档案编号")=="B064" or "B064" in o.name):print("OBJ",o.name,len(o.data.vertices),[m.name for m in o.data.materials],flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(Path(a[1]).resolve()))
