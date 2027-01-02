import bpy,sys
from pathlib import Path
from mathutils import Vector
args=sys.argv[sys.argv.index("--")+1:]
with bpy.data.libraries.load(str(Path(args[0]).resolve()),link=False) as(src,dst):
 cols=[n for n in src.collections if any(k in n for k in ("B105","教14楼","B020","阶梯教室"))]
 chosen=[n for n in src.objects if any(k in n for k in ("B105","教14楼","B020","阶梯教室","OSM 校园地表","w437731463","w437731462","草坪","草皮","绿地","树干","绿篱","花池","铺装","石板","石坪","乔木","草地"))]
 dst.collections=cols;dst.objects=chosen
for c in dst.collections:
 if c and c.name not in [k.name for k in bpy.context.scene.collection.children_recursive]:bpy.context.scene.collection.children.link(c)
for o in dst.objects:
 if o and o.name not in bpy.context.scene.objects:bpy.context.scene.collection.objects.link(o)
bpy.context.view_layer.update()
s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get()
for y in [208.9+i*.8 for i in range(35)]:
 x=204.474+(202.051-204.474)*(y-203.725)/(264.236-203.725)
 row=[]
 for d in (.15,.3,.6,.9,1.2,1.5,1.8,2.1,2.5,3.0):
  ok,q,_,_,o,_=s.ray_cast(dg,Vector((x+d,y,1.0)),Vector((0,0,-1)),distance=1.25)
  row.append((d,o.name if o else "",round(q.z,4)))
 print(round(y,3),row,flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(Path(args[1]).resolve()))
