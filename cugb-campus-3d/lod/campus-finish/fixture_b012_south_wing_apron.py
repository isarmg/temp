import bpy,sys
from pathlib import Path
args=sys.argv[sys.argv.index("--")+1:]
f=str(Path(args[0]).resolve())
with bpy.data.libraries.load(f,link=False) as(src,dst):
 cols=[n for n in src.collections if any(k in n for k in ("B012","学19楼","学19南侧"))]
 chosen=[n for n in src.objects if any(k in n for k in ("B012","学19楼","学19南侧","OSM 校园地表","w437731462","w1478721521","w1478721522","草坪","草皮","绿地","树干","绿篱","花池","铺装","石板","石坪","乔木","草地","行道树"))]
 print('selected',len(cols),len(chosen),flush=True)
 dst.collections=cols;dst.objects=chosen
for c in dst.collections:
 if c and c.name not in [k.name for k in bpy.context.scene.collection.children_recursive]:bpy.context.scene.collection.children.link(c)
for o in dst.objects:
 if o and o.name not in bpy.context.scene.objects:bpy.context.scene.collection.objects.link(o)
bpy.context.view_layer.update()
from mathutils import Vector
s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get()
for y in [282.05+i*.5 for i in range(25)]:
 x=227.915+(226.974-227.915)*(y-282.005)/(326.988-282.005)
 row=[]
 for d in (.02,.15,.3,.6,.8,1.0,1.15,1.3,1.5,2.0,2.5,3.0):
  ok,q,_,_,o,_=s.ray_cast(dg,Vector((x+d,y,1.0)),Vector((0,0,-1)),distance=1.25)
  row.append((d,o.name if o else "",round(q.z,4)))
 print(round(y,3),row,flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(Path(args[1]).resolve()))
