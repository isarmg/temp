"""B023 upper atrium grid: actual visible 6 x 8 cells in two dated images."""
import bpy,bmesh,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_conference_roof_fields import signature,pos,T
from build_east_gate import Batches
GROUP="B023 · 采光顶实见六乘八格"
MASK="B023 · 采光格架源可逆遮罩"
A="B023 · 门架 · 采光跨梁"
B="B023 · 门架 · 采光跨次梁"
GLASS="B023 · 门架 · 采光玻璃"
LONG="B023 采光顶 · 九道横梁"
SHORT="B023 采光顶 · 七道纵梁"
X0,X1=-21.91,-6.38
Y0,Y1=19.49,43.03
def apply(s):
 root=next(o for o in s.objects if o.get("档案编号")=="B023" and o.get("地图ID")=="w299166909")
 assert GROUP not in bpy.data.collections
 c=bpy.data.collections.new(GROUP);s.collection.children.link(c)
 c["证据"]="Esri Wayback 49999/12718 native z19; 2025及2026两期同一采光大格架六列八行，见b023-roof-fields-evidence.tsv；不推定结构尺寸。"
 c["玻璃原签名"]=signature(s.objects[GLASS])
 old=[s.objects[A],s.objects[B]]
 for o,n in zip(old,(8,6)):
  assert len(o.data.vertices)==n*8
  c[o.name+"原签名"]=signature(o)
  vg=o.vertex_groups.new(name=MASK)
  m=o.modifiers.new(MASK,"MASK");m.vertex_group=vg.name
 g=Batches(c)
 primary=old[0].data.materials[0];secondary=old[1].data.materials[0]
 def box(n,m,x,y,z,w,d,h):
  q=pos(x,y,z);g.box(n,m,*q,w,d,h,T)
 for j in range(9):box(LONG,primary,(X0+X1)/2,Y0+(Y1-Y0)*j/8,41.86,X1-X0,.22,.36)
 for i in range(7):box(SHORT,secondary,X0+(X1-X0)*i/6,(Y0+Y1)/2,42.03,.117,Y1-Y0,.144)
 for o in g.flush():
  bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free()
  mx=o.matrix_world.copy();o.parent=root;o.matrix_parent_inverse=root.matrix_world.inverted();o.matrix_world=mx
 bpy.context.view_layer.update()
 return check(s)
def check(s):
 c=bpy.data.collections[GROUP];by={o.name:o for o in c.objects};assert set(by)=={LONG,SHORT}
 assert signature(s.objects[GLASS])==c["玻璃原签名"]
 dg=bpy.context.evaluated_depsgraph_get()
 for n,nbox in ((A,8),(B,6)):
  o=s.objects[n];assert signature(o)==c[n+"原签名"] and len(o.data.vertices)==8*nbox
  assert o.modifiers[MASK].show_viewport and o.modifiers[MASK].show_render
  assert len(o.evaluated_get(dg).data.polygons)==0
 for n,num in ((LONG,9),(SHORT,7)):
  o=by[n];assert len(o.data.vertices)==8*num
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0;bm.free()
 def ray(x,y,z,exp,d=.7):
  h,q,_,_,o,_=s.ray_cast(dg,pos(x,y,z),Vector((0,0,-1)),distance=d)
  assert h and o.name==exp,(x,y,z,exp,o.name if h else None)
 hit=0
 # Existing thin glass across aperture remains above cross beams; below-glass rays
 # exercise all independent old-to-new grid positions, keeping sight lines open.
 for j in range(1,8):
  y=Y0+(Y1-Y0)*j/8
  for i in range(6):
   x=X0+(X1-X0)*(i+.5)/6;ray(x,y,42.085,LONG);hit+=1
 for i in range(1,6):
  x=X0+(X1-X0)*i/6
  for j in range(8):
   y=Y0+(Y1-Y0)*(j+.5)/8;ray(x,y,42.105,SHORT);hit+=1
 opens=0
 for i in range(6):
  for j in range(8):
   x=X0+(X1-X0)*(i+.5)/6;y=Y0+(Y1-Y0)*(j+.5)/8
   h,q,_,_,o,_=s.ray_cast(dg,pos(x,y,42.085),Vector((0,0,-1)),distance=.6)
   assert not h,(i,j,o.name if h else None);opens+=1
 return {"editable_meshes":2,"cross_beams":9,"long_beams":7,"visible_cells":48,"actual_beam_rays":hit,"open_below_glass_controls":opens,"old_glass_and_old_beams_preserved":True}
