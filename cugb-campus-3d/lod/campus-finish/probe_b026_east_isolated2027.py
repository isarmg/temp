"""Read-only actual B026 template inspection; do not install geometry."""
import bpy,sys
from pathlib import Path
from mathutils import Vector
HERE=Path(__file__).resolve().parent;sys.path[:0]=[str(HERE),str(HERE.parent),str(HERE.parent.parent)]
import refine_dorm15_east_visible as e
import refine_dorm15_east_more081 as more
s=next(s for s in bpy.data.scenes if e.ROOT in s.objects)
bpy.context.window.scene=s;bpy.context.view_layer.update()
r=e.root_for(s);o=s.objects[e.OLD]
v=[o.matrix_world@q.co for q in o.data.vertices]
def l(q):
 p=q-e.A;return (p.dot(e.T),p.dot(e.N),p.z)
print("ROOT",r.name,"OLD",o.name,"polys",len(o.data.polygons),flush=True)
for face in o.data.polygons:
 xyz=[l(v[i])for i in face.vertices]
 u,n,z=[sum(q[k]for q in xyz)/len(xyz)for k in range(3)]
 if 9.5<u<20.5 and abs(n-.042)<.006 and z>3:
  bounds=[(round(min(q[k]for q in xyz),5),round(max(q[k]for q in xyz),5))for k in range(3)]
  print("OLD TEMPLATE",face.index,"center",tuple(round(q,5)for q in(u,n,z)),"bounds",bounds,"material",o.data.materials[face.material_index].name,flush=True)
d=bpy.context.evaluated_depsgraph_get()
for u in (11.19,11.7,12.3,12.9,13.5,14.1,14.7,15.1,15.375,15.7,16.05,16.6,17.2):
 for z in (4.75,10.67):
  ok,q,_,i,h,_=s.ray_cast(d,e._world(u,.45,z),-e.N,distance=.6)
  print("HIT",u,z,h.name if ok else "-",round(l(q)[1],5) if ok else None,i,flush=True)
for u in (14.8,15.375,16.0):
 ok,q,_,i,h,_=s.ray_cast(d,e._world(u,.45,1.45),-e.N,distance=.6)
 print("DOOR",u,h.name if ok else "-",round(l(q)[1],5) if ok else None,i,flush=True)
print("OLD EAST CHECK",e.check(s),flush=True)
print("OLD MORE CHECK",more.check(s),flush=True)
print("READ ONLY PROBE COMPLETE",flush=True)
