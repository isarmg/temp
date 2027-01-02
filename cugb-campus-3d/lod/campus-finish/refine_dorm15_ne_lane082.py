"""Photographed flagstone approach to B026 northeast branch (081/b, 082/r)."""
import bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_dorm9_se_lower2025 import satellite_overlay
GROUP="学15东北081–082 · 北支巷实景灰石铺装"
NAME="学15东北081–082 · 连续北支巷灰石面"
TAG="dorm15_ne_lane082_20270102"
ROOT="B026 · 学15楼 · w346765171"
ROAD="residential · w544569991"
SAT="S2B_50TMK_20260923_0_L2A"
SRC="https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/"
SOURCE=SRC+"63820800/imgs/mobile_b.jpg；"+SRC+"63820801/imgs/mobile_r.jpg"
# Original OSM road's physical west/east boundary lines. Limit to visible
# portion between B026 NE corner and the existing two stone bollards.
X0,X1=110.3,121.3
def edge(x):return 193.404 + (x-92.445)*(193.677-193.404)/(130.747-92.445)
def upper(x):return 198.404 + (x-92.409)*(198.677-198.404)/(130.711-92.409)
POLY=[(X0,edge(X0)+.18),(X1,edge(X1)+.18),(X1,upper(X1)-.18),(X0,upper(X0)-.18)]
ROAD_Z=.05196
BOTTOM=.05146
TOP=.073
def geom():
 v=[(x,y,z)for z in (BOTTOM,TOP)for x,y in POLY]
 return v,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
def tree(o,dg):
 e=o.evaluated_get(dg)
 return BVHTree.FromPolygons([e.matrix_world@v.co for v in e.data.vertices],[tuple(f.vertices)for f in e.data.polygons])
def samples():
 for i in range(44):
  x=X0+.125+i*.25
  for j in range(18):
   yield Vector((x,edge(x)+.285+j*.25,0))
def hit(t,p):
 return t.ray_cast(p+Vector((0,0,.25)),Vector((0,0,-1)),.4)[0]
def pre(s):
 r=s.objects[ROOT];assert r.get("档案编号")=="B026" and r.get("地图ID")=="w346765171"
 road=s.objects[ROAD];dg=bpy.context.evaluated_depsgraph_get();t=tree(road,dg)
 n=0
 for p in samples():
  q=hit(t,p);assert q is not None and abs(q.z-ROAD_Z)<.00015,(p,q);n+=1
 return n
def material():
 n=GROUP+" · 浅灰错缝石板"
 m=bpy.data.materials.new(n);m.use_nodes=True;m.diffuse_color=(.57,.56,.54,1)
 ns=m.node_tree.nodes;ls=m.node_tree.links
 p=ns["Principled BSDF"];p.inputs["Roughness"].default_value=.8
 tex=ns.new("ShaderNodeTexBrick");tex.offset=.5;tex.offset_frequency=2
 for k,val in {"Scale":1,"Brick Width":.88,"Row Height":.54,"Mortar Size":.0035,"Mortar Smooth":.001,"Color1":(.53,.53,.51,1),"Color2":(.65,.64,.61,1),"Mortar":(.35,.35,.33,1)}.items():tex.inputs[k].default_value=val
 ls.new(ns.new("ShaderNodeNewGeometry").outputs["Position"],tex.inputs["Vector"])
 ls.new(tex.outputs["Color"],p.inputs["Base Color"])
 bump=ns.new("ShaderNodeBump");bump.invert=True;bump.inputs["Strength"].default_value=.3;bump.inputs["Distance"].default_value=.003
 ls.new(tex.outputs["Fac"],bump.inputs["Height"]);ls.new(bump.outputs["Normal"],p.inputs["Normal"])
 return m
def apply(s):
 assert bpy.data.collections.get(GROUP) is None;pre(s)
 c=bpy.data.collections.new(GROUP);s.collection.children.link(c)
 c["依据"]=SOURCE;c["范围"]="仅两机位明确可见的东北支巷近段浅灰石板。宽长按原路边界估配，非现场测绘，未建自行车、车辆及内庭未知铺面。"
 m=bpy.data.meshes.new(NAME);v,f=geom();m.from_pydata(v,[],f);m.update()
 o=bpy.data.objects.new(NAME,m);c.objects.link(o);m.materials.append(material());o[TAG]=True;o["依据"]=SOURCE
 bpy.context.view_layer.update();return check(s)
def check(s):
 n=pre(s);c=bpy.data.collections[GROUP];assert {o.name for o in c.objects}=={NAME}
 o=s.objects[NAME];assert o.get(TAG) and o.visible_get()
 v,f=geom();assert len(o.data.vertices)==len(v) and len(o.data.polygons)==len(f)
 assert all((o.matrix_world@q.co-Vector(p)).length<.0001 for p,q in zip(v,o.data.vertices))
 bm=bmesh.new();bm.from_mesh(o.data)
 try:assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0
 finally:bm.free()
 dg=bpy.context.evaluated_depsgraph_get();t=tree(o,dg);ray=control=clear=contact=refs=0
 for p in samples():
  h,q,_,_,ob,_=s.ray_cast(dg,p+Vector((0,0,.25)),Vector((0,0,-1)),distance=.25)
  assert h and ob==o and abs(q.z-TOP)<.00015,(p,ob.name if h else None,q);ray+=1
 for x,y in ((X0-.1,196),(X1+.1,196),(115,edge(115)+.1),(115,upper(115)-.1),(115,192.9),(115,199.2)):
  h,q,_,_,ob,_=s.ray_cast(dg,Vector((x,y,.25)),Vector((0,0,-1)),distance=.25)
  assert not h or ob!=o;control+=1
 lo=[min(p[k]for p in v)for k in range(3)];hi=[max(p[k]for p in v)for k in range(3)]
 for old in s.objects:
  if old==o or old.type!="MESH" or old.hide_render or old.hide_viewport:continue
  bb=[old.matrix_world@Vector(q)for q in old.bound_box]
  if any(max(q[k]for q in bb)<lo[k] or min(q[k]for q in bb)>hi[k] for k in range(3)):continue
  if old.name==SAT:
   assert satellite_overlay(old);refs+=1;continue
  ov=t.overlap(tree(old,dg))
  if old.name==ROAD:
   # The sole intended contact is a half-mm seating into the old road surface.
   assert all(abs((old.matrix_world@q.co).z-ROAD_Z)<.00015 for q in old.data.vertices)
   contact+=1
  else:assert not ov,(old.name,len(ov));clear+=1
 assert contact==1
 area=abs(sum(x*y1-x1*y for (x,y),(x1,y1) in zip(POLY,POLY[1:]+POLY[:1]))/2)
 return {"new_meshes":1,"estimated_area_m2":round(area,3),"visible_length_m":X1-X0,"actual_old_road_rays":n,"actual_new_scene_rays":ray,"outside_control_rays":control,"ordinary_neighbors_clear":clear,"exact_old_road_contact":contact,"reference_pairs":refs}
