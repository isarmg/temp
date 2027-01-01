"""B023 south hall pale striped roof field and central dark patch, common two image dates."""
import bpy,bmesh,math,json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_conference_roof_fields import pos,signature,material,T
from facade_landmarks import Batches
GROUP="B023 · 南楼低厅浅条带与中央深色屋面"
ROOF="B023 · 南楼 · 低层屋面"
BASE="B023 南楼 · 浅灰屋面覆盖"
RIBS="B023 南楼 · 可编辑纵向条带"
PATCH="B023 南楼 · 中部深色矩形"
BOUNDS=(-6.3,24.0,-37.0,-10.8)
DARK=(4.2,13.8,-28.4,-18.9)
Z=11.20
N=29
def samples(b,n=9):
 a,z,c,d=b
 for i in range(n):
  for j in range(n):yield a+(z-a)*(i+.5)/n,c+(d-c)*(j+.5)/n
def apply(s):
 root=next(o for o in s.objects if o.get("档案编号")=="B023" and o.get("地图ID")=="w299166909")
 assert GROUP not in bpy.data.collections
 old=s.objects[ROOF];dg=bpy.context.evaluated_depsgraph_get()
 for x,y in samples(BOUNDS):
  h,q,_,_,o,_=s.ray_cast(dg,pos(x,y,Z+.3),Vector((0,0,-1)),distance=.5)
  assert h and o==old and abs(q.z-Z)<.002,(x,y,o.name if h else None)
 group=bpy.data.collections.new(GROUP);s.collection.children.link(group);group["证据"]="Esri Wayback 49999+12718原生z19，相同南楼屋面浅色条带与中央深矩形，见b023-roof-fields-evidence.tsv"
 group["原屋面签名"]=signature(old)
 group["原网格签名"]=json.dumps({o.name:signature(o) for o in (root,*root.children_recursive) if o.type=="MESH"},ensure_ascii=False,sort_keys=True)
 g=Batches(group);pale=material("B023 南楼浅灰屋面面层",(.59,.59,.55,1));rib=material("B023 南楼亮色屋面条带",(.74,.73,.68,1));dark=material("B023 南楼中央深灰矩形",(.26,.28,.27,1))
 def box(name,m,x0,x1,y0,y1,z0,z1):
  q=pos((x0+x1)/2,(y0+y1)/2,(z0+z1)/2)
  g.box(name,m,*q,x1-x0,y1-y0,z1-z0,T)
 x0,x1,y0,y1=BOUNDS;dx0,dx1,dy0,dy1=DARK
 box(BASE,pale,x0,x1,y0,y1,Z-.004,Z+.055)
 # A shallow stripe relief: no claim of material, slope or installed product.
 for i in range(N):
  x=x0+(x1-x0)*(i+.5)/N
  intervals=((y0,dy0-.015),(dy1+.015,y1)) if dx0-.13<x<dx1+.13 else ((y0,y1),)
  for a,b in intervals:box(RIBS,rib,x-.14,x+.14,a,b,Z+.055,Z+.195)
 box(PATCH,dark,dx0,dx1,dy0,dy1,Z+.055,Z+.205)
 for o in g.flush():
  bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free()
  mx=o.matrix_world.copy();o.parent=root;o.matrix_parent_inverse=root.matrix_world.inverted();o.matrix_world=mx
 bpy.context.view_layer.update()
 return check(s)
def check(s):
 c=bpy.data.collections[GROUP];o=s.objects[ROOF];assert signature(o)==c["原屋面签名"]
 prior=json.loads(c["原网格签名"]);assert all(signature(s.objects[n])==h for n,h in prior.items())
 by={o.name:o for o in c.objects};assert set(by)=={BASE,RIBS,PATCH}
 for a in by.values():
  bm=bmesh.new();bm.from_mesh(a.data);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0;bm.free()
  assert max((a.matrix_world@v.co).z for v in a.data.vertices)<11.445
 tree=BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons])
 for x,y in samples(BOUNDS):
  q,*_=tree.ray_cast(pos(x,y,Z+.3),Vector((0,0,-1)),.5);assert q and abs(q.z-Z)<.002
 dg=bpy.context.evaluated_depsgraph_get();count=0
 def ray(x,y,exp,z):
  nonlocal count
  h,q,_,_,ob,_=s.ray_cast(dg,pos(x,y,Z+.5),Vector((0,0,-1)),distance=.6)
  assert h and ob.name==exp and abs(q.z-z)<.002,(x,y,ob.name if h else None);count+=1
 x0,x1,y0,y1=BOUNDS;dx0,dx1,dy0,dy1=DARK
 for i in range(N):
  x=x0+(x1-x0)*(i+.5)/N
  for y in (y0+1,y1-1):ray(x,y,RIBS,Z+.195)
 for x,y in samples(DARK,5):ray(x,y,PATCH,Z+.205)
 for i in range(N-1):
  x=x0+(x1-x0)*(i+1)/N;ray(x,y0+2,BASE,Z+.055)
 for x,y in ((-7.4,-22),(24.8,-20),(0,-40),(10,-6)):ray(x,y,ROOF,Z)
 return {"editable_closed_meshes":3,"nominal_stripe_count":N,"original_actual_support_probes":81,"actual_surface_rays":count,"original_mesh_signatures":len(prior)}
