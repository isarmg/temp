import bpy,sys
from pathlib import Path
args=sys.argv[sys.argv.index("--")+1:]
with bpy.data.libraries.load(str(Path(args[0]).resolve()),link=False) as(src,dst):
 dst.collections=[n for n in src.collections if any(k in n for k in ("B031","校医院"))]
 dst.objects=[n for n in src.objects if any(k in n for k in ("校医院","B031","OSM 校园地表","w544569994","w627111142"))]
 dst.texts=[n for n in src.texts if "校医院牌" in n]
for c in dst.collections:
 if c and c.name not in [k.name for k in bpy.context.scene.collection.children_recursive]:bpy.context.scene.collection.children.link(c)
for o in dst.objects:
 if o and o.name not in bpy.context.scene.objects:bpy.context.scene.collection.objects.link(o)
for t in dst.texts:t.use_fake_user=True
for o in dst.objects:
 if o and o.name in ("校医院北翼 · 原墙浅退刀体","校医院北翼 · 窗龛刀体"):o.hide_set(True)
bpy.context.view_layer.update()
for o in bpy.context.scene.objects:
 if '校医院南翼 · ' in o.name: print(o.name,len(o.data.vertices),flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(Path(args[1]).resolve()))
