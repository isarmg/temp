"""B019 east wall near north end: independently photographed low hedge, bounded inner patch."""
import bpy,bmesh,json,math,random
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_b023_north_east_grass_2027 import signature
from refine_teach12_frontage import mat
from build_east_gate import Batches
COL='B019 · 东墙近北实景低绿篱'
P='B019东墙近北绿篱 · '
BASE='OSM 校园地表';ROAD='residential · w437731465'
X0,X1,Y0,Y1=278.0,279.2,252.7,260.3
Z0,Z1=-.02,.075
SRC='校方073/b直接东墙绿篱，独立072/r同一东墙、自行车蓝牌及树列；仅保守近墙段，非测绘，不补原路位置不明的弯角、路缘和遮挡的延续。'
def cast(s,d,x,y,z=.95):
 ok,q,_,_,o,_=s.ray_cast(d,Vector((x,y,z)),Vector((0,0,-1)),distance=1.5)
 assert ok,(x,y);return o,q.z
def grid():
 for i in range(6):
  for j in range(38):yield X0+(i+.5)*(X1-X0)/6,Y0+(j+.5)*(Y1-Y0)/38
def old(s):
 q=[]
 for o in s.objects:
  if o.type!='MESH' or o.name.startswith(P):continue
  bb=[o.matrix_world@Vector(v) for v in o.bound_box]
  if o.name.startswith(('B019','教12北侧','教12西侧')) or o.name in (BASE,ROAD) or (min(v.x for v in bb)<290 and max(v.x for v in bb)>271 and min(v.y for v in bb)<268 and max(v.y for v in bb)>248):q.append(o)
 return q
def solid(c,n,vs,fs,m):
 me=bpy.data.meshes.new(P+n);me.from_pydata(vs,[],fs);me.update()
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
 o=bpy.data.objects.new(P+n,me);c.objects.link(o);me.materials.append(m);o['依据']=SRC;return o
def apply(s):
 assert COL not in bpy.data.collections
 bpy.context.window.scene=s;bpy.context.view_layer.update()
 d=bpy.context.evaluated_depsgraph_get()
 for x,y in grid():
  o,z=cast(s,d,x,y);assert o.name==BASE and abs(z+.02)<.0003,(x,y,o.name,z)
 # Original nearby meshes, including generic hedge point geometry, unchanged.
 hist={o.name:signature(o)for o in old(s)}
 c=bpy.data.collections.new(COL);s.collection.children.link(c);c['依据']=SRC;c['原件签名']=json.dumps(hist,ensure_ascii=False)
 earth=mat(P+'裸土',(.23,.2,.145));leaf=mat(P+'常绿低篱',(.075,.14,.039));tip=mat(P+'叶面',(.12,.20,.064))
 # One closed soil bed, about 1.2m nominal planting depth, does not fill adjacent 14m space.
 poly=[(X0,Y0),(X1,Y0),(X1,Y1),(X0,Y1)]
 solid(c,'连续植床',[(x,y,z)for z in (Z0,Z1)for x,y in poly],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],earth)
 b=Batches(c);rng=random.Random(739019)
 num=math.ceil((Y1-Y0-.48)/.24)+1;ys=[Y0+.24+i*(Y1-Y0-.48)/(num-1)for i in range(num)]
 for y in ys:
  for x in (X0+.39,X1-.39):
   b.ellipsoid(P+'修剪连续篱体',leaf,x,y,.329,.255,.24,.254,10,6)
   b.ellipsoid(P+'连续叶簇',tip,x+rng.uniform(-.025,.025),y+rng.uniform(-.025,.025),.545+rng.uniform(-.022,.022),.19,.16,.12,8,5)
 for o in b.flush():o['依据']=SRC
 c['代表性群簇轴']=json.dumps(ys)
 bpy.context.view_layer.update();return check(s)
def check(s):
 c=s.collection.children[COL];assert len(c.objects)==3
 hist=json.loads(c['原件签名']);assert all(signature(s.objects[n])==v for n,v in hist.items())
 bpy.context.window.scene=s;bpy.context.view_layer.update();d=bpy.context.evaluated_depsgraph_get()
 count=0
 for x,y in grid():
  o,z=cast(s,d,x,y);assert o.name.startswith(P) and z>=Z1-.0003,(x,y,o.name,z);count+=1
 for y in json.loads(c['代表性群簇轴']):
  for x in (X0+.39,X1-.39):
   o,z=cast(s,d,x,y);assert o.name.startswith(P) and z>.60,(x,y,o.name,z);count+=1
 for y in (Y0+.05,Y1-.05,254.4,257.3,259.2):
  for x in (X0-.06,X1+.06,280.1,285.0):
   o,z=cast(s,d,x,y);assert o.name==BASE and abs(z+.02)<.0003,(x,y,o.name,z);count+=1
 for y in (Y0-.08,Y1+.08):
  for x in (X0+.2,X1-.2):
   o,z=cast(s,d,x,y);assert o.name==BASE and abs(z+.02)<.0003,(x,y,o.name,z);count+=1
 for o in c.objects:
  bm=bmesh.new();bm.from_mesh(o.data)
  try:assert all(e.is_manifold for e in bm.edges) and abs(bm.calc_volume(signed=True))>0,o.name
  finally:bm.free()
 # True visible mesh overlaps: terrain only supports bottom plus own foliage/soil.
 from refine_grandstand_west_walk import tree as wt
 def tree(q):return wt(q,d)
 near=0
 for o in c.objects:
  bb=[o.matrix_world@Vector(v)for v in o.bound_box];a=[min(v[k]for v in bb)for k in range(3)];b=[max(v[k]for v in bb)for k in range(3)];tr=tree(o)
  for v in old(s):
   if v.name==BASE or v.hide_render or not v.visible_get():continue
   box=[v.matrix_world@Vector(q)for q in v.bound_box]
   if any(max(q[k]for q in box)<a[k] or min(q[k]for q in box)>b[k]for k in range(3)):continue
   assert not tr.overlap(tree(v)),(o.name,v.name);near+=1
 return {'new_closed_meshes':3,'protected_old_meshes':len(hist),'physical_BVH_probes':count,'old_visible_mesh_bbox_pairs':near,'nominal_soil_area_m2':round((X1-X0)*(Y1-Y0),4),'nominal_length_m':round(Y1-Y0,4),'original_road_and_north_hedges_preserved':True}
