"""Conservative directly visible section of Leiyuan west curved gray-stone walk."""
import bpy,bmesh,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from leiyuan_north_walk import polygon_solid,mat
from refine_dorm9_se_lower2025 import satellite_overlay
OLD="磊园中部 · 连续可编辑石铺步道及廊基"
GROUP="磊园 · 西侧弯石径117 · 局部实景"
TAG="leiyuan_west_curved_walk117"
NAMES=("磊园西侧117 · 连续灰石弯径","磊园西侧117 · 北段浅石缘","磊园西侧117 · 南段浅石缘")
GRASS="冬日广场 · 原边界草皮";TREE="自然分枝树干";Z=.060;BASE=.0235
WEST=[(46.0,91.5),(45.9,90),(46.4,88.6),(47.0,87),(47.5,85.5),(48.0,84.4),(48.7,82.5),(50.2,80.5),(52.4,78.6)]
EAST=[(48.2,91.5),(48.4,90),(49.0,88.6),(49.4,87),(50.0,85.5),(50.7,84.2),(51.8,82.5),(53,81.1),(54.35,79.5)]
POLY=WEST+EAST[::-1]
SRC="https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/"
SOURCE=SRC+"63820836/imgs/mobile_l.jpg；"+SRC+"63820836/imgs/mobile_r.jpg；"+SRC+"63820835/imgs/mobile_f.jpg；Esri Wayback 12718/41468/49999 tile 19/198504/431578"
def curb_strip(row,sign):
 row=[Vector(p) for p in row];row[0]+=(row[1]-row[0]).normalized()*.12;row[-1]+=(row[-2]-row[-1]).normalized()*.12
 inner=[]
 for i,p in enumerate(row):
  a=(row[min(i+1,len(row)-1)]-row[max(0,i-1)]).normalized();n=Vector((-a.y,a.x))*sign
  inner.append(tuple(p+n*.085))
 return [tuple(p)for p in row]+inner[::-1]
def inside(p,poly=POLY):
 x,y=p;v=False
 for (a,b),(c,d) in zip(poly,poly[1:]+poly[:1]):
  if (b>y)!=(d>y)and x<(c-a)*(y-b)/(d-b)+a:v=not v
 return v
def samples():
 for i in range(90):
  x=45.4+i*.11
  for j in range(130):
   y=78+j*.11
   if inside((x,y)):yield x,y
def bv(o):
 return BVHTree.FromObject(o,bpy.context.evaluated_depsgraph_get())
def poly_area():
 return abs(sum(a[0]*b[1]-a[1]*b[0]for a,b in zip(POLY,POLY[1:]+POLY[:1])))/2
def length():
 pts=[Vector(((a[0]+b[0])*.5,(a[1]+b[1])*.5))for a,b in zip(WEST,EAST)]
 return sum((a-b).length for a,b in zip(pts,pts[1:]))
def pre(scene):
 old=scene.objects[OLD];assert min((old.matrix_world@v.co-Vector((62.65,85.10,.065))).length for v in old.data.vertices)<.0002
 g=bv(scene.objects[GRASS]);t=bv(scene.objects[TREE]);n=0
 for x,y in samples():
  q=g.ray_cast(Vector((x,y,.15)),Vector((0,0,-1)),.4)[0]
  assert q is not None and abs(q.z-.024)<.00015,(x,y,q)
  assert t.ray_cast(Vector((x,y,1.7)),Vector((0,0,-1)),1.68)[0]is None,(x,y)
  n+=1
 assert n==2796,n
 return n
def apply(scene):
 assert not bpy.data.collections.get(GROUP);pre(scene)
 c=bpy.data.collections.new(GROUP);scene.collection.children.link(c);c["来源"]=SOURCE
 c["限制"]="仅117站近地可见的约14m南北弯段，现有黄廊柱锚点和相机眼高估配；独立116/f仅场景佐证，航片遮挡未测定两端，不造远端连接。现有花圃、蓝亭、树和原草保留。"
 floor=polygon_solid(c,NAMES[0],POLY,lambda x,y:Z,BASE,scene.objects[OLD].data.materials[0])
 curbmat=mat("磊园西侧117 · 低浅灰石缘材质",(.52,.51,.46))
 a=polygon_solid(c,NAMES[1],curb_strip(EAST[:5],-1),lambda x,y:Z+.014,Z+.0002,curbmat)
 b=polygon_solid(c,NAMES[2],curb_strip(WEST[4:],1),lambda x,y:Z+.014,Z+.0002,curbmat)
 for o in(floor,a,b):o[TAG]=True;o["依据"]=SOURCE
 bpy.context.view_layer.update();return check(scene)
def check(scene):
 count=pre(scene);c=bpy.data.collections[GROUP];assert {o.name for o in c.objects}==set(NAMES)
 obs=[scene.objects[n]for n in NAMES];floor=obs[0];assert floor.data.materials[0]==scene.objects[OLD].data.materials[0]
 for o in obs:
  assert o.get(TAG)and o.visible_get()and not o.hide_render
  bm=bmesh.new();bm.from_mesh(o.data)
  try:assert all(e.is_manifold for e in bm.edges)and bm.calc_volume(signed=True)>0
  finally:bm.free()
 f=bv(floor);dg=bpy.context.evaluated_depsgraph_get();actual=0
 for x,y in samples():
  q=f.ray_cast(Vector((x,y,.2)),Vector((0,0,-1)),.3)[0];assert q is not None and abs(q.z-Z)<.0002
  h,p,_,_,o,_=scene.ray_cast(dg,Vector((x,y,.18)),Vector((0,0,-1)),distance=.3)
  assert h and o in obs,(x,y,o.name if h else "")
  actual+=1
 assert actual==count==2796
 # Edges sit on the common paved surface: each upper vertex's x/y must
 # have real floor below, excluding exact boundary vertices by moving inward.
 edges=0
 for o in obs[1:]:
  t=bv(o)
  for poly in o.data.polygons:
   p=o.matrix_world@poly.center
   if abs(p.z-(Z+.014))>.0001:continue
   assert f.ray_cast(p+Vector((0,0,.1)),Vector((0,0,-1)),.3)[0]is not None
   assert t.ray_cast(p+Vector((0,0,.1)),Vector((0,0,-1)),.2)[0]is not None;edges+=1
 pairs=0;support=0;refs=0
 for o in obs:
  t=bv(o);bb=[o.matrix_world@Vector(q)for q in o.bound_box]
  lo=[min(q[i]for q in bb)for i in range(3)];hi=[max(q[i]for q in bb)for i in range(3)]
  for old in scene.objects:
   if old in obs or old.type!="MESH"or old.hide_render or old.hide_viewport:continue
   vv=[old.matrix_world@Vector(q)for q in old.bound_box]
   if any(max(q[i]for q in vv)<lo[i]-.0005 or min(q[i]for q in vv)>hi[i]+.0005 for i in range(3)):continue
   if old.name=="S2B_50TMK_20260923_0_L2A":assert satellite_overlay(old);refs+=1;continue
   hit=t.overlap(bv(old))
   if old.name==GRASS and o==floor:
    assert BASE==.0235;support+=len(hit);continue
   assert not hit,(o.name,old.name,len(hit));pairs+=1
 assert support>0
 for i,a in enumerate(obs):
  for b in obs[i+1:]:assert not bv(a).overlap(bv(b))
 return {"new_meshes":3,"area_m2":round(poly_area(),3),"centerline_m":round(length(),3),"original_grass_and_trunk_rays":count,"new_surface_scene_rays":actual,"edge_support_rays":edges,"ordinary_neighbor_checks":pairs,"grass_support_pairs":support,"reference_pairs":refs}
