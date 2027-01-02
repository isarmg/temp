"""B028 eastern frontage observed perpendicular parking bank.
Actual public photo and leaf-off aerial support a limited road-side segment."""
import bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_dorm9_se_lower2025 import satellite_overlay
GROUP="学16东南中北路 · 实景沥青停车带"
NAMES=("学16东南停车 · 连续沥青铺面","学16东南停车 · 可编辑白色分位线")
TAG="dorm16_east_parking2023_20270102";ROOT="B028 · 学16楼 · w361378723";ROAD="中北路";GROUND="OSM 校园地表";SAT="S2B_50TMK_20260923_0_L2A"
SRC="https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/"
SOURCE=SRC+"69064699/imgs/mobile_f.jpg；"+SRC+"69066646/imgs/mobile_f.jpg；"+SRC+"69066646/imgs/mobile_l.jpg；Esri Wayback 12718 z19"
# Original OSM west road edge from original road polygon cross-sections.
# Parking addition on the building side only; preserve exact traffic lane.
Y0,Y1=49.5,75.5;DEPTH=4.92;TOP=.0534;BOTTOM=-.0205
def west(y):return 129.5669315149338-.02296520578995*(y-50)
def east_edge(y):return west(y)-.006
def inner(y):return east_edge(y)-DEPTH
def xy(u,y):return (inner(y)+u,y)
class Mesh:
 def __init__(self):self.v=[];self.f=[]
 def strip(self,a,b,y0,y1,z0,z1):
  i=len(self.v);p=[xy(a,y0),xy(b,y0),xy(b,y1),xy(a,y1)]
  self.v.extend((x,y,z)for z in (z0,z1)for x,y in p)
  self.f.extend(tuple(i+j for j in t)for t in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)))
def geometry():
 floor,paint=Mesh(),Mesh();floor.strip(0,DEPTH,Y0,Y1,BOTTOM,TOP)
 # Ten representative perpendicular divisions consistent with visible layout,
 # not a surveyed count or actual present-day parking regulation.
 paint.strip(DEPTH-.108,DEPTH-.015,49.95,75.05,TOP+.0002,TOP+.0025)
 for j in range(11):
  y=50+j*2.5;paint.strip(.06,DEPTH-.111,y-.045,y+.045,TOP+.0002,TOP+.0025)
 return floor,paint
def tree(o,dg):
 e=o.evaluated_get(dg)
 return BVHTree.FromPolygons([e.matrix_world@v.co for v in e.data.vertices],[tuple(p.vertices)for p in e.data.polygons])
def hit(t,x,y):
 return t.ray_cast(Vector((x,y,.25)),Vector((0,0,-1)),.4)[0]
def samples():
 for i in range(104):
  y=Y0+.125+i*.25
  for j in range(19):
   u=.135+j*.25;yield xy(u,y)
def pre(scene):
 root=scene.objects[ROOT];assert (root.get("档案编号"),root.get("地图ID"))==("B028","w361378723")
 dg=bpy.context.evaluated_depsgraph_get();g=tree(scene.objects[GROUND],dg);road=tree(scene.objects[ROAD],dg);n=joins=0
 for x,y in samples():
  q=hit(g,x,y);assert q and abs(q.z+.02)<.00015,(x,y,q);n+=1
 for j in range(52):
  y=Y0+.25+j*.5
  h=hit(road,west(y)+.06,y);assert h and abs(h.z-TOP)<.00015,(y,h)
  assert hit(road,west(y)-.025,y) is None,(y,west(y));joins+=2
 return n,joins
def white():
 m=bpy.data.materials.new(NAMES[1]+"材质");m.use_nodes=True;m.diffuse_color=(.74,.73,.69,1)
 p=m.node_tree.nodes["Principled BSDF"];p.inputs["Base Color"].default_value=m.diffuse_color;p.inputs["Roughness"].default_value=.85
 return m
def apply(scene):
 assert bpy.data.collections.get(GROUP) is None;pre(scene)
 c=bpy.data.collections.new(GROUP);scene.collection.children.link(c);c["依据"]=SOURCE
 c["范围"]="仅照片与冬季航影支持的学16东侧近南段停车铺面和垂直白线；车位数/宽长为模型估配，不是现场测绘、现行停车管理或车辆重建。"
 mats=(scene.objects[ROAD].data.materials[0],white())
 for name,g,m in zip(NAMES,geometry(),mats):
  me=bpy.data.meshes.new(name);me.from_pydata(g.v,[],g.f);me.update();o=bpy.data.objects.new(name,me);c.objects.link(o);me.materials.append(m);o[TAG]=True;o["依据"]=SOURCE
 bpy.context.view_layer.update();return check(scene)
def check(scene):
 n,joins=pre(scene);c=bpy.data.collections[GROUP];assert {o.name for o in c.objects}==set(NAMES)
 obs=[scene.objects[n]for n in NAMES];gs=geometry();dg=bpy.context.evaluated_depsgraph_get();ts=[]
 for o,g in zip(obs,gs):
  assert o.get(TAG) and o.visible_get() and len(o.data.vertices)==len(g.v)
  assert all((o.matrix_world@v.co-Vector(p)).length<.00012 for v,p in zip(o.data.vertices,g.v))
  bm=bmesh.new();bm.from_mesh(o.data)
  try:assert all(e.is_manifold for e in bm.edges)and bm.calc_volume(signed=True)>0
  finally:bm.free()
  ts.append(tree(o,dg))
 ray=marks=outside=near=contact=refs=0
 for x,y in samples():
  h,q,_,_,o,_=scene.ray_cast(dg,Vector((x,y,.25)),Vector((0,0,-1)),distance=.25)
  assert h and ((o==obs[0]and abs(q.z-TOP)<.00015)or(o==obs[1]and abs(q.z-TOP-.0025)<.00015)),(x,y,o.name if h else None);ray+=1
 for j in range(11):
  y=50+j*2.5
  for u in (.3,1.2,2.1,3.1,4.2):
   x,_=xy(u,y);q=hit(ts[1],x,y);assert q and abs(q.z-TOP-.0025)<.00015;marks+=1
 for j in range(50):
  y=50+j*.50;x,_=xy(DEPTH-.061,y);q=hit(ts[1],x,y);assert q and abs(q.z-TOP-.0025)<.00015;marks+=1
 for y,u in ((52,-.1),(62,-.1),(73,-.1),(52,DEPTH+.1),(62,DEPTH+.1),(73,DEPTH+.1),(49.35,1.),(75.65,1.)):
  x,_=xy(u,y);h,q,_,_,o,_=scene.ray_cast(dg,Vector((x,y,.25)),Vector((0,0,-1)),distance=.25)
  assert not h or o not in obs;outside+=1
 for o,t,g in zip(obs,ts,gs):
  lo=[min(p[k]for p in g.v)for k in range(3)];hi=[max(p[k]for p in g.v)for k in range(3)]
  for old in scene.objects:
   if old in obs or old.type!="MESH"or old.hide_render or old.hide_viewport:continue
   bb=[old.matrix_world@Vector(q)for q in old.bound_box]
   if any(max(q[k]for q in bb)<lo[k]or min(q[k]for q in bb)>hi[k]for k in range(3)):continue
   if old.name==SAT:assert satellite_overlay(old);refs+=1;continue
   ov=t.overlap(tree(old,dg))
   if old.name==GROUND and o==obs[0]:assert ov and abs(lo[2]-BOTTOM)<.00015;contact+=1
   else:assert not ov,(o.name,old.name,len(ov));near+=1
 assert contact==1 and not ts[0].overlap(ts[1])
 return {"new_meshes":2,"estimated_parking_area_m2":round(DEPTH*(Y1-Y0),3),"nominal_representative_stalls":10,"estimated_visible_length_m":Y1-Y0,"actual_ground_rays":n,"actual_road_edge_rays":joins,"actual_scene_surface_rays":ray,"paint_surface_probes":marks,"boundary_control_rays":outside,"ordinary_neighbor_checks":near,"exact_ground_contact":contact,"reference_pairs":refs}
