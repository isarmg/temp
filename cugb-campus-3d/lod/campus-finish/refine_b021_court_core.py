"""B021 学17楼: reversible aperture of the overlapping, strictly evidenced courtyard core.

No claim on courtyard full size, bottom elevation, inner windows, entrances or roof apparatus.
"""
import bpy,bmesh,hashlib,struct
from mathutils import Vector
from mathutils.bvhtree import BVHTree
COL="学17楼 B021 · 两期航影可证中庭芯"
CUT="B021中庭 · 共识开敞区域原始切除体（不渲染）"
MOD="B021中庭 · 可逆通开共识芯"
ROOT="B021 · 学17楼 · w299166889"
MARK="B021两期中庭证据"
X0,X1,Y0,Y1=75.5,92.,291.5,297.
ZCUT=41.99 # nominal 8 m upper roof recess only; no surveyed courtyard depth
OFFICIAL="https://www.cugb.edu.cn/xyfg2/39116.jhtml"
TILE="https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/"
def sig(o):
 p=bytearray()
 for v in o.data.vertices:p.extend(struct.pack("<fff",*v.co))
 for f in o.data.polygons:p.extend(struct.pack("<h",len(f.vertices)));p.extend(struct.pack("<"+"i"*len(f.vertices),*f.vertices))
 return hashlib.sha256(p).hexdigest()
def surface(o,dg):
 e=o.evaluated_get(dg);m=e.to_mesh();bm=bmesh.new();bm.from_mesh(m)
 assert all(ed.is_manifold for ed in bm.edges)
 v=abs(bm.calc_volume());bm.free()
 tree=BVHTree.FromPolygons([e.matrix_world@x.co for x in m.vertices],[tuple(f.vertices) for f in m.polygons]);e.to_mesh_clear()
 return tree,v
def apply_b021_court_core(scene,parent,layers):
 root=scene.objects[ROOT];assert root.get("档案编号")=="B021" and len(root.data.vertices)==24 and len(root.data.polygons)==32
 assert not root.modifiers.get(MOD) and not bpy.data.collections.get(COL)
 c=bpy.data.collections.new(COL);(parent or scene.collection).children.link(c)
 c[MARK]=OFFICIAL+" ; "+TILE+"49999/19/198500/431578 ; "+TILE+"12718/19/198500/431578"
 c["范围"]="仅共同可辨中央院最保守核心；上部8m为名义示意退进，不假设完整内院边缘、下沉深度、内墙构造和院底。"
 c["原顶点签名"]=sig(root)
 c["原修改器名"]=list(m.name for m in root.modifiers)
 assert len(root.modifiers)>=1 and "可逆切出西南灰塔低屋顶" in root.modifiers
 bpy.context.view_layer.update();old,vol=surface(root,bpy.context.evaluated_depsgraph_get());c["原评估体积"]=vol
 for x in (X0+.2,(X0+X1)/2,X1-.2):
  for y in (Y0+.2,(Y0+Y1)/2,Y1-.2):
   p,*_=old.ray_cast((x,y,52),(0,0,-1),60);assert p is not None and abs(p.z-49.99)<.03
 m=bpy.data.meshes.new(CUT);m.from_pydata([(x,y,z) for z in (ZCUT,50.6) for x,y in ((X0,Y0),(X1,Y0),(X1,Y1),(X0,Y1))],[],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
 m.update();o=bpy.data.objects.new(CUT,m);c.objects.link(o);o[MARK]=True;o.display_type="WIRE";o.hide_render=True;o.hide_set(True)
 o["说明"]="真实院下沉深度未知，暂仅去除旧占位上部8m；刀体下界仅为模型表达止界，不是实测院底，不建院底构造。"
 cut=root.modifiers.new(MOD,"BOOLEAN");cut.operation="DIFFERENCE";cut.solver="EXACT";cut.object=o
 bpy.context.view_layer.update()
 return check_b021_court_core(scene,layers)
def check_b021_court_core(scene,layers):
 c=bpy.data.collections[COL];root=scene.objects[ROOT];mod=root.modifiers[MOD];o=mod.object
 assert sig(root)==c["原顶点签名"] and len(root.data.vertices)==24 and len(root.data.polygons)==32
 assert [m.name for m in root.modifiers if m!=mod]==list(c["原修改器名"])
 assert mod.type=="BOOLEAN" and mod.operation=="DIFFERENCE" and mod.solver=="EXACT" and mod.show_render and mod.show_viewport
 assert o in c.objects[:] and o.hide_render and o.hide_get()
 bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges) and abs(bm.calc_volume())>500;bm.free()
 view=bpy.context.view_layer;view.update();tree,vol=surface(root,bpy.context.evaluated_depsgraph_get())
 exp=(X1-X0)*(Y1-Y0)*(49.99-ZCUT)
 assert abs(c["原评估体积"]-vol-exp)<1.,(c["原评估体积"],vol,exp)
 n=0
 for i in range(11):
  for j in range(7):
   x=X0+.1+i*(X1-X0-.2)/10;y=Y0+.1+j*(Y1-Y0-.2)/6
   p,*_=tree.ray_cast((x,y,52),(0,0,-1),60);assert p is not None and abs(p.z-ZCUT)<.03,(x,y,p)
   n+=1
 # Independently verify the central aperture in scene raycast, not only root BVH.
 dg=bpy.context.evaluated_depsgraph_get()
 for x in (X0+.2,(X0+X1)/2,X1-.2):
  for y in (Y0+.2,(Y0+Y1)/2,Y1-.2):
   hit,p,no,idx,ob,mat=scene.ray_cast(dg,(x,y,49.80),(0,0,-1),distance=20)
   # Existing floating roof label is kept; root must not block the aperture.
   assert hit and ob==root and abs(p.z-ZCUT)<.03,(x,y,p,ob.name if ob else None)
   n+=1
 # Retain outer roof perimeter and old edges, never modify a prior facade.
 for x,y in ((72,293),(94,294),(85,289),(84,299),(65,310),(103,300),(95,270),(69,280),(60,310),(99,278)):
  p,*_=tree.ray_cast((x,y,52),(0,0,-1),60);assert p is not None and abs(p.z-49.99)<.03,(x,y,p)
  n+=1
 # Existing wall made by the evaluated Boolean at four core edges.
 for pt,d in (((X0+.25,294,46),(-1,0,0)),((X1-.25,294,46),(1,0,0)),((84,Y0+.25,46),(0,-1,0)),((84,Y1-.25,46),(0,1,0))):
  p,*_=tree.ray_cast(pt,d,.6);assert p is not None and abs((p-Vector(pt)).length-.25)<.02,(pt,p)
  n+=1
 mod.show_viewport=False
 try:
  view.update();old,vol0=surface(root,bpy.context.evaluated_depsgraph_get())
  assert abs(vol0-c["原评估体积"])<.1
  for x,y in ((X0+.2,Y0+.2),(84,294),(X1-.2,Y1-.2)):
   p,*_=old.ray_cast((x,y,52),(0,0,-1),60);assert p is not None and abs(p.z-49.99)<.03
   n+=1
 finally:mod.show_viewport=True;view.update()
 return {"new_editable_cutter":1,"core_area_m2":90.75,"old_root_vertices":24,"nominal_upper_recess_m":8.0,"removed_volume_m3":round(exp,2),"actual_BVH_and_scene_probes":n}
