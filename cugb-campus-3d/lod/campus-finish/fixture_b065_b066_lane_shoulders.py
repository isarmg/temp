import bpy,sys
from pathlib import Path
from mathutils import Vector
args=sys.argv[sys.argv.index("--")+1:]
with bpy.data.libraries.load(str(Path(args[0]).resolve()),link=False) as (src,dst):
 chosen=[n for n in src.objects if any(k in n for k in ("B065","B066","校史馆","校史館","w980542748","w1478721524","中北路","校园地面","校园底","地面底板","学校地面","馆前","OSM 校园地表","馆北"))]
 # Includes source parent objects and ground if known.
 for n in src.objects:
  if any(k in n for k in ("地表","地基","OSM","地面")) and n not in chosen and len(n)<50:print("GROUND?",n,flush=True)
 cols=[n for n in src.collections if ("B066 · 校史馆巷南面" in n or "B065" in n or "校史馆" in n or "校史館" in n)]
 print("COLLECTIONS",cols,flush=True)
 print("SELECTED",len(chosen),flush=True);dst.objects=chosen;dst.collections=cols
for c in dst.collections:
 if c and c.name not in bpy.context.scene.collection.children:bpy.context.scene.collection.children.link(c)
for o in dst.objects:
 if o and o.name not in bpy.context.scene.objects:
  bpy.context.scene.collection.objects.link(o)
bpy.context.view_layer.update()
for o in dst.objects:
 if not o or o.type not in ('MESH','CURVE'):continue
 p=[o.matrix_world@Vector(v) for v in o.bound_box];mi=[min(v[i]for v in p) for i in range(3)];ma=[max(v[i]for v in p) for i in range(3)]
 if mi[0]<161. and ma[0]>143 and mi[1]<204.2 and ma[1]>196.2:
  print("B",o.name,mi,ma, 'parent',o.parent.name if o.parent else None, 'hidden',o.hide_render,flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(Path(args[1]).resolve()))
