import bpy,sys
from pathlib import Path
a=sys.argv[sys.argv.index("--")+1:]
with bpy.data.libraries.load(str(Path(a[0]).resolve()),link=False) as (src,dst):
 dst.collections=[n for n in src.collections if ("B021" in n or "学17" in n) and n not in bpy.data.collections]
 dst.objects=[n for n in src.objects if ("B021" in n or "学17楼" in n) and n not in bpy.data.objects]
 print("SELECT",dst.collections,len(dst.objects),flush=True)
for c in dst.collections:
 if c and c.name not in bpy.context.scene.collection.children:bpy.context.scene.collection.children.link(c)
for o in dst.objects:
 if o and o.name not in bpy.context.scene.objects:bpy.context.scene.collection.objects.link(o)
bpy.context.view_layer.update()
assert sum(1 for o in bpy.context.scene.objects if o.get("档案编号")=="B021")==1
bpy.ops.wm.save_as_mainfile(filepath=str(Path(a[1]).resolve()))
