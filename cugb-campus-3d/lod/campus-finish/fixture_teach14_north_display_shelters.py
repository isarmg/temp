import bpy,sys
from pathlib import Path
from mathutils import Vector
args=sys.argv[sys.argv.index("--")+1:]
with bpy.data.libraries.load(str(Path(args[0]).resolve()),link=False) as (src,dst):
 cols=[n for n in src.collections if "B105" in n or "教14楼" in n or "学19南侧 · 教14" in n]
 chosen=[n for n in src.objects if any(k in n for k in ("B105","教14楼","OSM 校园地表","w437731463","w437731462","学19南侧 ·","宣传橱窗"))]
 print("COLS",cols,flush=True);print("SELECTED",len(chosen),flush=True)
 dst.collections=cols;dst.objects=chosen
for c in dst.collections:
 if c and c.name not in bpy.context.scene.collection.children:bpy.context.scene.collection.children.link(c)
for o in dst.objects:
 if o and o.name not in bpy.context.scene.objects:bpy.context.scene.collection.objects.link(o)
bpy.context.view_layer.update()
s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get()
for x in (181.7,182.0,182.5,183.,183.5,184.,184.5,185.,186.,187.,188.,190.,194.,196.,197.,198.,199.,200.,201.,202.):
 a=[]
 for j in range(24):
  y=265.+j*.2
  ok,q,_,_,o,_=s.ray_cast(dg,Vector((x,y,4)),Vector((0,0,-1)),distance=4.3)
  if ok:a.append((round(y,2),o.name,round(q.z,4)))
 print("X",x,a,flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(Path(args[1]).resolve()))
