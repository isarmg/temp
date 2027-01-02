"""B015 west-door narrow hard approach bounded by existing doorway/road."""
import bpy,bmesh,json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_dorm10_west_entry import Face,PREFIX
from refine_b023_north_east_grass_2027 import signature
from refine_grandstand_west_walk import tree
from build_east_gate import noise_mat
COL="B015 · 学10西门107-108 · 灰色短接步面"
P="学10西门短接 · "
NAME=P+"连续灰色硬质通行面"
BASE="OSM 校园地表";ROAD="residential · w544569995";STEP=PREFIX+"门口门槛"
SRC="校方107/f北近及108/l南远独立机位：同一西门、三挑阳台及门外硬质地；校方2020/2024收发室西入口指引。只接原门槛与原路近端，非测绘；不补停车、草边、遮挡大前坪。"
IN=.400;TOP=.05244;BOT=-.020
Z=Vector((0,0,1))
def frame(s):
 r,=[o for o in s.objects if o.get("档案编号")=="B015"];assert r.get("地图ID")=="w244249226"
 return Face(r)
def cast(s,d,f,u,v):
 ok,q,_,_,o,_=s.ray_cast(d,f.p(u,v,.32),-Z,distance=.50);assert ok,(u,v)
 return o.name,q.z
def road_tree(s):
 o=s.objects[ROAD]
 return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons])
def edge(t,f,u):
 def hit(v):return t.ray_cast(f.p(u,v,.25),-Z,.4)[0]
 a,b=.5,5.5
 assert hit(a) is None and hit(b) is not None,(u,hit(a),hit(b))
 for _ in range(20):
  m=(a+b)/2
  if hit(m) is None:a=m
  else:b=m
 q=hit(b+.014);assert q is not None and abs(q.z-TOP)<.0003,(u,q)
 return b
def sections(s,f):
 a,b,*_=f.mouth;a-=.065;b+=.065;t=road_tree(s)
 return [(a+(b-a)*i/24,edge(t,f,a+(b-a)*i/24)-.008)for i in range(25)]
def points(sec):
 for (u,v),(uu,vv) in zip(sec,sec[1:]):
  a=(u+uu)/2;b=(v+vv)/2
  for j in range(12):yield a,IN+(b-IN)*(j+.5)/12
def controls(s,d,f,sec):
 rows=[]
 for u in (sec[0][0]-.065,sec[-1][0]+.065):
  r=edge(road_tree(s),f,u)
  for v in (IN+.03,(IN+r)/2,r-.05):
   n,z=cast(s,d,f,u,v);rows.append([u,v,n,round(z,5)])
 for u,r in sec[1:-1:4]:
  for v,n,h in ((.36,STEP,.096),(r+.05,ROAD,TOP)):
   nm,z=cast(s,d,f,u,v);assert nm==n and abs(z-h)<.00035,(u,v,nm,z)
   rows.append([u,v,nm,round(z,5)])
 return rows
def protected(s):
 out=[]
 for o in s.objects:
  if o.type!="MESH" or o.name.startswith(P):continue
  if o.name.startswith(("B015","学10","会议中心东侧")) or o.name in (ROAD,BASE):out.append(o);continue
  p=[o.matrix_world@Vector(v)for v in o.bound_box]
  if min(v.x for v in p)<-89 and max(v.x for v in p)>-104 and min(v.y for v in p)<145 and max(v.y for v in p)>129:out.append(o)
 return out
def apply(s):
 assert COL not in bpy.data.collections
 bpy.context.window.scene=s;bpy.context.view_layer.update();d=bpy.context.evaluated_depsgraph_get();f=frame(s);sec=sections(s,f)
 assert all(v-IN>1.0 and v-IN<4.8 for u,v in sec)
 n=0
 for u,v in points(sec):
  nm,z=cast(s,d,f,u,v);assert nm==BASE and abs(z-BOT)<.0003,(u,v,nm,z);n+=1
 ctrl=controls(s,d,f,sec);hist={o.name:signature(o)for o in protected(s)}
 c=bpy.data.collections.new(COL);s.collection.children.link(c);c["依据"]=SRC;c["旧签名"]=json.dumps(hist,ensure_ascii=False);c["旧控制"]=json.dumps(ctrl,ensure_ascii=False);c["原裸地探针"]=n;c["实路边"]=json.dumps(sec)
 poly=[(sec[0][0],IN),*sec,(sec[-1][0],IN)]
 k=len(poly);verts=[f.p(u,v,z)for z in (BOT,TOP)for u,v in poly];faces=[tuple(reversed(range(k))),tuple(range(k,2*k))]+[(i,(i+1)%k,(i+1)%k+k,i+k)for i in range(k)]
 me=bpy.data.meshes.new(NAME);me.from_pydata(verts,[],faces);me.update()
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0;bm.to_mesh(me);bm.free()
 o=bpy.data.objects.new(NAME,me);c.objects.link(o);me.materials.append(noise_mat(P+"浅灰硬面","959088","b1aba0",.9,5.,120,.001));o["依据"]=SRC
 bpy.context.view_layer.update();return check(s)
def check(s):
 c=s.collection.children[COL];o=c.objects[NAME];assert len(c.objects)==1
 hist=json.loads(c["旧签名"]);assert all(signature(s.objects[n])==h for n,h in hist.items())
 bpy.context.window.scene=s;bpy.context.view_layer.update();d=bpy.context.evaluated_depsgraph_get();f=frame(s);sec=sections(s,f)
 assert all(abs(u-u0)<.0002 and abs(v-v0)<.0002 for (u,v),(u0,v0) in zip(sec,json.loads(c["实路边"])))
 n=0
 for u,v in points(sec):
  nm,z=cast(s,d,f,u,v);assert nm==NAME and abs(z-TOP)<.0003,(u,v,nm,z);n+=1
 assert n==c["原裸地探针"]
 assert controls(s,d,f,sec)==json.loads(c["旧控制"])
 bm=bmesh.new();bm.from_mesh(o.data)
 try:assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0
 finally:bm.free()
 bb=[o.matrix_world@Vector(q)for q in o.bound_box];lo=[min(v[k]for v in bb)for k in range(3)];hi=[max(v[k]for v in bb)for k in range(3)];t=tree(o,d);count=0
 for other in s.objects:
  if other==o or other.name==BASE or other.type!="MESH" or other.hide_render or other.hide_viewport or not other.visible_get():continue
  q=[other.matrix_world@Vector(v)for v in other.bound_box]
  if any(max(v[k]for v in q)<lo[k] or min(v[k]for v in q)>hi[k]for k in range(3)):continue
  assert not t.overlap(tree(other,d)),other.name;count+=1
 area=sum((b[0]-a[0])*((b[1]+a[1])/2-IN)for a,b in zip(sec,sec[1:]))
 return {"new_closed_meshes":1,"old_mesh_signatures":len(hist),"old_ground_probes":n,"actual_new_surface_probes":n,"old_outside_and_threshold_road_controls":len(json.loads(c["旧控制"])),"old_visible_bbox_BVH_candidates":count,"nominal_width_m":round(sec[-1][0]-sec[0][0],4),"actual_nominal_area_m2":round(area,4),"nominal_road_edges_d_m":[round(sec[0][1]+.008,5),round(sec[-1][1]+.008,5)]}
