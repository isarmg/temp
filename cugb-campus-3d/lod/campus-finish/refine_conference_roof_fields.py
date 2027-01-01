"""B023: two large, persistent raised roof fields visible in paired native imagery."""
import bpy,bmesh,math,hashlib,json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
GROUP="B023 · 北楼南翼两处实见屋面凸体"
ROOF="B023 · 北楼 · 退台屋面"
SOURCES="Esri Wayback 49999 + 12718 原生z19影像；见b023-roof-fields-evidence.tsv"
OX,OY=-140.02,169.54
T=math.atan(.04)
# Relative to full upper tower roof corners, two stable rectangles; visually fitted.
FIELDS=(("B023 屋面 · 西灰矩形体",(-18.2,-6.1,10.4,18.0),1.08),
        ("B023 屋面 · 东灰矩形体",(-.9,14.8,10.7,18.1),1.20))
Z=43.65
def pos(x,y,z):return Vector((OX+math.cos(T)*x-math.sin(T)*y,OY+math.sin(T)*x+math.cos(T)*y,z))
def signature(o):
 h=hashlib.sha256()
 for v in o.data.vertices:h.update(str(tuple(round(c,6) for c in v.co)).encode())
 for f in o.data.polygons:h.update(str((tuple(f.vertices),f.material_index)).encode())
 h.update(str(tuple(round(c,6) for r in o.matrix_world for c in r)).encode())
 h.update(str((o.hide_viewport,o.hide_render)).encode())
 return h.hexdigest()
def samples(bounds):
 a,b,c,d=bounds
 for i in range(7):
  for j in range(7):yield a+(b-a)*(i+.5)/7,c+(d-c)*(j+.5)/7
def material(name,rgba):
 m=bpy.data.materials.get(name) or bpy.data.materials.new(name);m.diffuse_color=rgba;m.use_nodes=True
 s=m.node_tree.nodes.get("Principled BSDF");s.inputs["Base Color"].default_value=rgba;s.inputs["Roughness"].default_value=.84
 return m
def roof_tree(o):
 return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(f.vertices) for f in o.data.polygons])
def apply(scene):
 root=next(o for o in scene.objects if o.get("档案编号")=="B023" and o.get("地图ID")=="w299166909")
 assert GROUP not in bpy.data.collections
 old=scene.objects[ROOF];tree=roof_tree(old);dg=bpy.context.evaluated_depsgraph_get()
 count=0
 for _,b,_ in FIELDS:
  for x,y in samples(b):
   p=pos(x,y,Z+.40);h,l,_,_,o,_=scene.ray_cast(dg,p,Vector((0,0,-1)),distance=.70)
   assert h and o==old and abs(l.z-Z)<.002,(x,y,o.name if h else None);count+=1
 c=bpy.data.collections.new(GROUP);scene.collection.children.link(c);c["证据"]=SOURCES;c["原屋面签名"]=signature(old);c["新增前真实支承"]=count
 c["旧根对象数"]=len(root.children_recursive)
 c["旧网格签名"]=json.dumps({o.name:signature(o) for o in (root,*root.children_recursive) if o.type=="MESH"},ensure_ascii=False,sort_keys=True)
 side=material("B023屋面凸体浅灰侧面",(.44,.43,.39,1))
 top=material("B023屋面凸体灰色顶面",(.34,.34,.32,1))
 for name,(x0,x1,y0,y1),h in FIELDS:
  vs=[pos(x,y,z) for z in (Z-.004,Z+h) for x,y in ((x0,y0),(x1,y0),(x1,y1),(x0,y1))]
  faces=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
  m=bpy.data.meshes.new(name);m.from_pydata(vs,[],faces);m.materials.append(side);m.materials.append(top);m.polygons[1].material_index=1;m.update()
  o=bpy.data.objects.new(name,m);c.objects.link(o);o.parent=root;o.matrix_parent_inverse=root.matrix_world.inverted();o["用途"]="照片只确认可见矩形形体，不认定设备或用途"
 bpy.context.view_layer.update()
 return check(scene)
def check(scene):
 root=next(o for o in scene.objects if o.get("档案编号")=="B023" and o.get("地图ID")=="w299166909")
 c=bpy.data.collections[GROUP];old=scene.objects[ROOF];assert signature(old)==c["原屋面签名"] and c["新增前真实支承"]==98
 later=bpy.data.collections.get("B023 · 南楼低厅浅条带与中央深色屋面")
 later_count=0
 if later:
  assert {o.name for o in later.objects}=={"B023 南楼 · 浅灰屋面覆盖","B023 南楼 · 可编辑纵向条带","B023 南楼 · 中部深色矩形"}
  assert all(o.parent==root for o in later.objects)
  later_count=3
 atrium=bpy.data.collections.get("B023 · 采光顶实见六乘八格")
 if atrium:
  assert {o.name for o in atrium.objects}=={"B023 采光顶 · 九道横梁","B023 采光顶 · 七道纵梁"}
  assert all(o.parent==root for o in atrium.objects)
  later_count+=2
 assert len(root.children_recursive)==c["旧根对象数"]+2+later_count
 prior=json.loads(c["旧网格签名"]);assert prior and all(signature(scene.objects[n])==h for n,h in prior.items())
 by={o.name:o for o in c.objects};assert set(by)=={name for name,_,_ in FIELDS}
 tree=roof_tree(old);dg=bpy.context.evaluated_depsgraph_get();n=0
 for name,b,h in FIELDS:
  o=by[name];assert o.parent==root and not o.hide_render
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0;bm.free()
  assert {round((o.matrix_world@v.co).z,3) for v in o.data.vertices}=={round(Z-.004,3),round(Z+h,3)}
  for x,y in samples(b):
   l,*_=tree.ray_cast(pos(x,y,Z+.30),Vector((0,0,-1)),.5);assert l and abs(l.z-Z)<.002
   hit,q,_,_,ob,_=scene.ray_cast(dg,pos(x,y,Z+h+.3),Vector((0,0,-1)),distance=.5)
   assert hit and ob==o and abs(q.z-Z-h)<.002,(x,y,ob.name if hit else None);n+=1
 k=0
 for x,y in [(-23,9.4),(-21,15),(-4,12),(-3,17),(19,10),(21,17),(0,5),(12,6),(-11,6),(-25,11)]:
  hit,q,_,_,o,_=scene.ray_cast(dg,pos(x,y,Z+1.5),Vector((0,0,-1)),distance=1.6)
  assert hit and o==old and abs(q.z-Z)<.002,(x,y,o.name if hit else None);k+=1
 return {"editable_closed_meshes":len(by),"actual_roof_support_probes":98,"actual_new_top_probes":n,"old_roof_open_controls":k,"old_roof_preserved":True,"old_mesh_signatures":len(prior)}
