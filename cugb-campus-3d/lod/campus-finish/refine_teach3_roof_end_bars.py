"""B008 two persistent roof silhouettes from two registered imagery views.
The existing estimated roof slab and facades remain. Only
two disjoint supported positions are added. No inferred equipment function.
"""
import bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
COL="B008 · 教3楼两翼屋面实见凸体"
NW=Vector((436.039,176.537));NE=Vector((503.904,176.383));SW=Vector((436.571,150.182))
U=(NE-NW).normalized();V=(SW-NW).normalized()
BASE="B008 · 教3楼（数理学院、信息工程学院） · w1717"; Z=15.29
FIELDS=(
 ("教3楼屋面 · 西翼北端浅色凸体",(3.5,10.,1.5,4.5),.75,(.64,.63,.59)),
 ("教3楼屋面 · 东翼北端浅色凸体",(56.,62.5,1.5,4.5),.75,(.64,.63,.59)),
)
def pt(a,b,z):
 q=NW+U*a+V*b;return Vector((q.x,q.y,z))
def ray(s,d,a,b):
 ok,p,n,i,o,m=s.ray_cast(d,pt(a,b,70),Vector((0,0,-1)),distance=70)
 assert ok;return o,p
def own_bvh(o):
 return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(f.vertices) for f in o.data.polygons],all_triangles=False)
def dense(a):
 x0,x1,y0,y1=a
 for i in range(11):
  for j in range(11):
   yield (x0+(x1-x0)*i/10,y0+(y1-y0)*j/10)
def sample(a):
 x0,x1,y0,y1=a
 for i in (1,3,5,7,9):
  for j in (1,3,5,7,9):
   yield (x0+(x1-x0)*i/10,y0+(y1-y0)*j/10)
def create(c,name,a,h,color):
 x0,x1,y0,y1=a;q=((x0,y0),(x1,y0),(x1,y1),(x0,y1))
 verts=[pt(x,y,z)for z in (Z,Z+h) for x,y in q]
 faces=((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))
 m=bpy.data.meshes.new(name);m.from_pydata(verts,[],faces);m.update()
 mat=bpy.data.materials.new(name+" · 名义色");mat.diffuse_color=(*color,1);mat.use_nodes=True
 n=mat.node_tree.nodes.get("Principled BSDF");n.inputs["Base Color"].default_value=(*color,1);n.inputs["Roughness"].default_value=.78;m.materials.append(mat)
 bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0;bm.to_mesh(m);bm.free()
 o=bpy.data.objects.new(name,m);c.objects.link(o);o["证据"]="Wayback 41468、34007及49999屋面影像按屋顶外轮廓边线偏移配准。尺寸/高度为名义估配。"
 return o
def apply(s):
 assert COL not in bpy.data.collections and s.objects.get(BASE)
 d=bpy.context.evaluated_depsgraph_get()
 # Before any edit, both locations are clear and on the actual roof.
 for n,a,h,c in FIELDS:
  for x,y in dense(a):
   o,p=ray(s,d,x,y);assert o.name==BASE and abs(p.z-Z)<.004,(n,x,y,o.name,p.z)
 c=bpy.data.collections.new(COL);s.collection.children.link(c);c["说明"]="实见两个独立外形，原屋面与全部立面保留，未测高度及设备用途。"
 for n,a,h,col in FIELDS:create(c,n,a,h,col)
 bpy.context.view_layer.update()
 return check(s)
def check(s):
 c=bpy.data.collections[COL];assert {o.name for o in c.objects}=={item[0]for item in FIELDS}
 d=bpy.context.evaluated_depsgraph_get();slab=own_bvh(s.objects[BASE]);support=0;live=0;control=0
 for n,a,h,color in FIELDS:
  o=s.objects[n];bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0;bm.free()
  for x,y in dense(a):
   p,_,_,_=slab.ray_cast(pt(x,y,70),Vector((0,0,-1)),70);assert p and abs(p.z-Z)<.004;support+=1
  for x,y in sample(a):
   o,p=ray(s,d,x,y);assert o.name==n and abs(p.z-Z-h)<.004;live+=1
  a0,a1,b0,b1=a
  for x,y in ((a0-.25,(b0+b1)/2),(a1+.25,(b0+b1)/2),((a0+a1)/2,b0-.25),((a0+a1)/2,b1+.25)):
   o,p=ray(s,d,x,y)
  if o.name=="B008 · 屋顶编号":
   assert o.type=="FONT"
   hit,*_=slab.ray_cast(pt(x,y,70),Vector((0,0,-1)),70);assert hit and abs(hit.z-Z)<.004
  else:
   assert o.name==BASE and abs(p.z-Z)<.004,(o.name,x,y)
  control+=1
 for x,y in ((57,10),(61,19),(48,20),(32,19),(7,10),(10,15)):
  o,p=ray(s,d,x,y)
  if o.name=="B008 · 屋顶编号":
   assert o.type=="FONT"
   hit,*_=slab.ray_cast(pt(x,y,70),Vector((0,0,-1)),70);assert hit and abs(hit.z-Z)<.004
  else:
   assert o.name==BASE and abs(p.z-Z)<.004,(o.name,x,y)
  control+=1
 # Preserve the original inner courtyard opening: no new mesh there.
 for x,y in ((21,4),(33,6),(45,8)):
  for item in c.objects:
   q,*_=own_bvh(item).ray_cast(pt(x,y,70),Vector((0,0,-1)),70);assert q is None
 report={"editable_meshes":2,"prior_roof_support_probes":support,"actual_top_probes":live,"original_roof_clear_controls":control,"original_courtyard_preserved":True}
 print("B008 ROOF END BARS",report,flush=True);return report
