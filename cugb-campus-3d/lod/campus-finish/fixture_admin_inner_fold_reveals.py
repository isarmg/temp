import bpy,sys
from pathlib import Path
args=sys.argv[sys.argv.index("--")+1:]
with bpy.data.libraries.load(str(Path(args[0]).resolve()),link=False) as (src,dst):
 cols=[n for n in src.collections if "B018" in n or "行政楼" in n or "综合办公楼" in n]
 chosen=[n for n in src.objects if any(k in n for k in ("B018","政楼 · ","行政楼","OSM 校园地表","w437731463"))]
 print("COLS",cols,flush=True);print("SELECTED",len(chosen),flush=True)
 dst.collections=cols;dst.objects=chosen
for c in dst.collections:
 if c and c.name not in bpy.context.scene.collection.children:bpy.context.scene.collection.children.link(c)
for o in dst.objects:
 if o and o.name not in bpy.context.scene.objects:bpy.context.scene.collection.objects.link(o)
bpy.context.view_layer.update()
for o in bpy.context.scene.objects:
 if '内折 ·' in o.name:print(o.name,len(o.data.vertices),[m.name for m in o.data.materials],flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(Path(args[1]).resolve()))
