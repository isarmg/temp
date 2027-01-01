"""B012 west-wing three cross-date visible rooftop blocks. No equipment/function claims."""
import bpy,bmesh,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
COL="B012 · 学19楼西翼 · 跨期可辨三屋面浅矩形"
MARK="B012三屋面跨期实证"
CENTERS=((157.60,297.60),(157.67,293.08),(157.74,288.60))
WIDTH,LENGTH,RISE=2.70,3.20,.85
ROOT="B012 · 学19楼 · w244249222"
TILE="https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/"
UP=Vector((0,0,1))
def frame(s):
 r=s.objects[ROOT];assert r.get("档案编号")=="B012" and len(r.data.vertices)==24 and len(r.data.polygons)==32
 assert "B012 · 中央横屋面可逆降低" in r.modifiers
 z=max((r.matrix_world@v.co).z for v in r.data.vertices);assert abs(z-44.79)<.03
 t=Vector((226.974-146.659,326.988-326.792,0)).normalized();n=Vector((-t.y,t.x,0))
 return r,z,t,n
def base_bvh(r):
 dg=bpy.context.evaluated_depsgraph_get();e=r.evaluated_get(dg);m=e.to_mesh()
 tree=BVHTree.FromPolygons([e.matrix_world@v.co for v in m.vertices],[tuple(p.vertices) for p in m.polygons]);e.to_mesh_clear()
 return tree
def probes(center,t,n):
 a=Vector((*center,0))
 for u in (-.85,-.4,0,.4,.85):
  for v in (-.85,-.4,0,.4,.85):yield a+u*WIDTH/2*t+v*LENGTH/2*n
def apply_b012_roof_boxes(scene,parent,layers=None):
 bpy.context.view_layer.update();r,z,t,n=frame(scene);tree=base_bvh(r)
 assert COL not in bpy.data.collections
 dg=bpy.context.evaluated_depsgraph_get()
 for center in CENTERS:
  for p in probes(center,t,n):
   q,*_=tree.ray_cast(p+(z+2)*UP,-UP,5)
   assert q is not None and abs(q.z-z)<.01,(center,q)
   hit,q,_,_,o,_=scene.ray_cast(dg,p+(z+2)*UP,-UP,distance=5)
   assert hit and o==r and abs(q.z-z)<.01,(center,q,o.name if o else None)
 c=bpy.data.collections.new(COL);(parent or scene.collection).children.link(c)
 c[MARK]=TILE+"49999/19/198501/431579 ; "+TILE+"12718/19/198501/431579"
 c["说明"]="两期学19西高翼三处可辨浅色矩形，近似位置与名义凸高；不判断用途，不建未复核第4，不重建既有L形高翼和中央低屋面。"
 mats=[]
 for label,color in (("侧面",(.57,.56,.51)),("顶面",(.79,.80,.74))):
  m=bpy.data.materials.new("B012屋面矩形 · "+label);m.diffuse_color=(*color,1);m.use_nodes=True
  m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=(*color,1)
  mats.append(m)
 for i,center in enumerate(CENTERS,1):
  a=Vector((*center,0));pts=[a+dx*t+dy*n for dx,dy in ((-WIDTH/2,-LENGTH/2),(WIDTH/2,-LENGTH/2),(WIDTH/2,LENGTH/2),(-WIDTH/2,LENGTH/2))]
  vv=[tuple(q+h*UP) for h in (z-.008,z+RISE) for q in pts]
  fs=((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))
  m=bpy.data.meshes.new(f"B012西翼屋面 · 独立可见浅矩形 {i:02}（非用途定义）");m.from_pydata(vv,[],fs);m.update()
  for mat in mats:m.materials.append(mat)
  m.polygons[1].material_index=1;o=bpy.data.objects.new(m.name,m);c.objects.link(o);o[MARK]=True;o["序号"]=i
  o["名义估配"]="2.7m × 3.2m；凸起0.85m非实际测量"
 bpy.context.view_layer.update()
 return check_b012_roof_boxes(scene,layers)
def check_b012_roof_boxes(scene,layers=None):
 r,z,t,n=frame(scene);tree=base_bvh(r);c=bpy.data.collections[COL];parts=list(c.objects)
 assert len(parts)==3 and all(o.get(MARK) and o.type=="MESH" and not o.hide_render and not o.hide_get() for o in parts)
 dg=bpy.context.evaluated_depsgraph_get();tops=ground=gap=0
 for i,center in enumerate(CENTERS,1):
  o,=[q for q in parts if q["序号"]==i];bm=bmesh.new();bm.from_mesh(o.data)
  assert all(e.is_manifold for e in bm.edges) and abs(bm.calc_volume(signed=True)-WIDTH*LENGTH*(RISE+.008))<.01;bm.free()
  for p in probes(center,t,n):
   q,*_=tree.ray_cast(p+(z+RISE+2)*UP,-UP,6);assert q is not None and abs(q.z-z)<.01;ground+=1
   hit,q,_,_,obj,_=scene.ray_cast(dg,p+(z+RISE+2)*UP,-UP,distance=5)
   assert hit and obj==o and abs(q.z-z-RISE)<.002,(i,q,obj.name if obj else None)
   tops+=1
  for dx in (-2.0,2.0):
   for dy in (-1.,0.,1.):
    p=Vector((*center,0))+dx*t+dy*n+(z+RISE+1)*UP
    hit,q,_,_,obj,_=scene.ray_cast(dg,p,-UP,distance=4)
    assert hit and obj==r and abs(q.z-z)<.01,(i,dx,dy,q,obj.name if obj else None);gap+=1
 for a,b in zip(CENTERS,CENTERS[1:]):
  p=(Vector((*a,0))+Vector((*b,0)))*.5+(z+RISE+1)*UP
  hit,q,_,_,o,_=scene.ray_cast(dg,p,-UP,distance=4);assert hit and o==r and abs(q.z-z)<.01;gap+=1
 return {"editable_meshes":3,"new_tops":tops,"source_roof_support":ground,"unchanged_gap_rays":gap,"nominal_rise_m":RISE}
