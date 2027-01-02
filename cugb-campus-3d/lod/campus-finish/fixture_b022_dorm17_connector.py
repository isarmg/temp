"""Append actual relevant official exterior objects (not synthetic geometry).
blender -b -t 1 --python-exit-code 1 --python fixture_b022_dorm17_connector.py -- official.blend fixture.blend
"""
import bpy,sys
from pathlib import Path
from mathutils import Vector
args=sys.argv[sys.argv.index("--")+1:]
path=str(Path(args[0]).resolve())
with bpy.data.libraries.load(path,link=False) as (src,dst):
 print("LIST",len(src.objects),flush=True)
 for n in src.objects:
  if any(k in n for k in ("学17楼西侧","B022东南广场","w544569993","校园地面","校园底","地面底板","学校地面","学17楼西南","B021","教工餐厅","B022 ·","B027 ·")):
   print("N",n,flush=True)
 dst.objects=[n for n in src.objects if any(k in n for k in ("学17楼西侧","B022东南广场","w544569993","校园地面","校园底","地面底板","学校地面","学17楼西南","B021","教工餐厅","B022 ·","B027 ·"))]
for o in dst.objects:
 if o:
  bpy.context.scene.collection.objects.link(o)
for cn,prefix,exclude in (("教工餐厅 B022 · 东南实景石铺面","B022东南广场 · ","B022东南广场 · 连续石铺面"),("B022东南广场 · 连续实景铺面校正","B022东南广场 · 连续石铺面","")):
 c=bpy.data.collections.new(cn);bpy.context.scene.collection.children.link(c)
 for o in list(bpy.context.scene.collection.objects):
  if o.name.startswith(prefix) and o.name!=exclude:
   c.objects.link(o);bpy.context.scene.collection.objects.unlink(o)
bpy.context.view_layer.update()
for o in dst.objects:
 if not o or o.type not in ('MESH','CURVE'):continue
 p=[o.matrix_world@Vector(v) for v in o.bound_box]
 minima=[min(v[i] for v in p) for i in range(3)];maxima=[max(v[i] for v in p) for i in range(3)]
 if minima[0]<45.0 and maxima[0]>35 and minima[1]<280.2 and maxima[1]>270.9:
  print("B",o.name,minima,maxima,'parent',o.parent.name if o.parent else None,flush=True)
# Save fixture with actual old objects and their original materials/transforms.
bpy.ops.wm.save_as_mainfile(filepath=str(Path(args[1]).resolve()))
