import bpy,sys
from pathlib import Path
from mathutils import Vector
args=sys.argv[sys.argv.index("--")+1:]
with bpy.data.libraries.load(str(Path(args[0]).resolve()),link=False) as (src,dst):
 cols=[n for n in src.collections if ('B020' in n or '阶梯教室' in n or '求真路 · 教12楼' in n)]
 print("COLS",cols,flush=True)
 chosen=[n for n in src.objects if any(k in n for k in ("B020","阶梯教室","w437731462","w437731463","教12北侧","OSM 校园地表","树干","绿篱","草坪","绿地","木栅","栅栏","草地","绿化","枝干","乔木","分叉","主干","树根","北墙 ·","北窗 ·","东返"))]
 print("SELECTED",len(chosen),flush=True);dst.objects=chosen;dst.collections=cols
for c in dst.collections:
 if c and c.name not in bpy.context.scene.collection.children:bpy.context.scene.collection.children.link(c)
for o in dst.objects:
 if o and o.name not in bpy.context.scene.objects:
  bpy.context.scene.collection.objects.link(o)
bpy.context.view_layer.update()
for o in dst.objects:
 if not o or o.type not in ('MESH','CURVE'):continue
 p=[o.matrix_world@Vector(v)for v in o.bound_box];mi=[min(v[i]for v in p)for i in range(3)];ma=[max(v[i]for v in p)for i in range(3)]
 if mi[0]<241 and ma[0]>210 and mi[1]<269 and ma[1]>255.5:
  print("B",o.name,mi,ma,'parent',o.parent.name if o.parent else None, 'hidden',o.hide_render,flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(Path(args[1]).resolve()))
