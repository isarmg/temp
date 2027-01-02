"""B023 north tower east lawn photo-confirmed zone.
Additive on original ground, constrained to measured old road and confirmed near segment.
"""
import math,json,hashlib,struct
import bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from build_east_gate import noise_mat
COL="B023 · 北塔东基座102近端草坪与步口"
P="B023北塔东102 · "
SRC="校方102/r、101/l和102/b近端草坪木栅实见；官版道路边界和原门阶名义定位，非测绘。"
C=Vector((-140.02,169.54,0))
U=Vector((math.cos(math.atan(.04)),math.sin(math.atan(.04)),0))
V=Vector((-U.y,U.x,0))
Z=Vector((0,0,1))
ROAD="residential · w544569994"
BASE="OSM 校园地表"
STAIR="B023 · 东基座 · 入口踏步"
YS,YN=34.30,45.0
INNER=27.35
GZ=.09; CZ=.095; RZ=.05232
def p(x,y,z=0):return C+x*U+y*V+z*Z
def local(pt):
 q=pt-C;return q.dot(U),q.dot(V),q.z
def bvh(o):
 return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(f.vertices) for f in o.data.polygons])
def road_edge(tree,y):
 a,b=31.0,35.5
 def hit(x):
  return tree.ray_cast(p(x,y,.25),-Z,.4)[0]
 assert hit(a) is None and hit(b) is not None,(y,hit(a),hit(b))
 for i in range(19):
  m=(a+b)*.5
  if hit(m) is None:a=m
  else:b=m
 q=hit(b+.003);assert q is not None and abs(q.z-RZ)<.0003,(y,b,q)
 return b
def signature(o):
 h=hashlib.sha256()
 h.update(repr((o.name,o.type,tuple(tuple(r)for r in o.matrix_basis),tuple(tuple(r)for r in o.matrix_parent_inverse),o.parent.name if o.parent else None,tuple(sorted(c.name for c in o.users_collection)),o.hide_viewport,o.hide_render)).encode())
 for v in o.data.vertices:h.update(struct.pack("<3f",*v.co))
 for q in o.data.polygons:h.update(repr((tuple(q.vertices),q.material_index)).encode())
 h.update(repr(tuple(m.name if m else None for m in o.data.materials)).encode())
 return h.hexdigest()
def protected(s):
 out=[]
 for o in s.objects:
  if o.type!="MESH" or o.name.startswith(P):continue
  if o.name.startswith(("B023 ·","B023屋面","B023 屋面","餐饮西口102 ·")) or o.name in (ROAD,BASE):
   out.append(o);continue
  pts=[o.matrix_world@Vector(q) for q in o.bound_box]
  if min(q.x for q in pts)<-101 and max(q.x for q in pts)>-117 and min(q.y for q in pts)<222 and max(q.y for q in pts)>180:
   out.append(o)
 return out
def solid(name,c,verts,faces,mat):
 me=bpy.data.meshes.new(P+name);me.from_pydata(verts,[],faces);me.update()
 bm=bmesh.new();bm.from_mesh(me)
 try:
  bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
  assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0,name
  bm.to_mesh(me)
 finally:bm.free()
 o=bpy.data.objects.new(P+name,me);c.objects.link(o);me.materials.append(mat);o["依据"]=SRC
 return o
def prism(c,name,poly,z0,z1,mat):
 n=len(poly);vs=[p(x,y,z)for z in (z0,z1)for x,y in poly]
 fs=[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n)for i in range(n)]
 return solid(name,c,vs,fs,mat)
def band(c,name,a,b,z0,z1,mat):
 # Same vertex sequence on both sides, one continuous closed ribbon.
 return prism(c,name,list(a)+list(reversed(b)),z0,z1,mat)
def sections(tree):
 ys=[YS+i*(YN-YS)/20 for i in range(21)]
 return [(y,road_edge(tree,y))for y in ys]
def ray(s,d,x,y,z=.35,dist=.5):
 ok,q,n,i,o,m=s.ray_cast(d,p(x,y,z),-Z,distance=dist)
 assert ok,(x,y,z);return o,q.z
def apply(s):
 assert COL not in bpy.data.collections
 bpy.context.window.scene=s;bpy.context.view_layer.update()
 assert s.objects[ROAD] and s.objects[STAIR]
 road=bvh(s.objects[ROAD]);sec=sections(road)
 d=bpy.context.evaluated_depsgraph_get()
 # No preexisting plantation, old slab, stair, furniture, or paved section may be covered.
 for y,r in sec:
  for x in (INNER+.04,(INNER+r-.20)*.5,r-.28):
   o,z=ray(s,d,x,y);assert o.name==BASE and abs(z+.020)<.0003,(x,y,o.name,z)
 hist={o.name:signature(o)for o in protected(s)}
 c=bpy.data.collections.new(COL);s.collection.children.link(c)
 c["依据"]=SRC;c["原件签名"]=json.dumps(hist,ensure_ascii=False)
 c["原路边界局部坐标"]=json.dumps(sec)
 grass=noise_mat(P+"草面","537b28","769b32",.93,9.4,105,.002)
 stone=noise_mat(P+"低灰石缘","a8a8a0","c4c2b8",.9,4.3,145,.001)
 wood=noise_mat(P+"浅旧木","b6ad8a","d4caa6",.94,5.5,100,.0015)
 # Continuous near-lawn only. Eastern side follows actual old road while staying clear.
 # Reserve 0.20m old substrate between curb and actual road. No unproven north wrap.
 outside=[(r-.20,y)for y,r in sec]
 grass_edge=[(r-.34,y)for y,r in sec]
 poly= [(INNER,YS),*grass_edge,(INNER,YN)]
 prism(c,"连续草地",poly,-.02,GZ,grass)
 band(c,"路侧连续低灰石缘",outside,grass_edge,-.02,CZ,stone)
 # Low pickets close to road-facing edge; two narrow rails behind. Photo-based count is nominal.
 n=math.floor((YN-YS-.16)/.166)+1
 ys=[YS+.08+i*(YN-YS-.16)/(n-1)for i in range(n)]
 vs=[];fs=[]
 for y in ys:
  x=road_edge(road,y)-.40
  profile=[(y-.030,GZ),(y+.030,GZ),(y+.030,.328),(y,.365),(y-.030,.328)]
  off=len(vs);vs += [p(tx,t,z)for tx in (x-.026,x+.026)for t,z in profile]
  n1=len(profile)
  fs += [tuple(off+i for i in reversed(range(n1))),tuple(off+i for i in range(n1,n1*2))]
  fs += [tuple(off+i1 for i1 in (i,(i+1)%n1,(i+1)%n1+n1,i+n1))for i in range(n1)]
 solid("木栅竖条",c,vs,fs,wood)
 a=[(r-.43,y)for y,r in sec];b=[(r-.48,y)for y,r in sec]
 band(c,"上横木",a,b,.250,.283,wood)
 band(c,"下横木",a,b,.150,.183,wood)
 c["木栅位置"]=json.dumps(ys)
 bpy.context.view_layer.update()
 return check(s)
def check(s):
 c=s.collection.children[COL];assert len(c.objects)==5
 old=json.loads(c["原件签名"])
 assert all(signature(s.objects[n])==v for n,v in old.items())
 bpy.context.window.scene=s;bpy.context.view_layer.update();d=bpy.context.evaluated_depsgraph_get()
 road=bvh(s.objects[ROAD]);sec=sections(road)
 assert all(abs(a-b)<.0002 and y==y2 for (y,a),(y2,b)in zip(sec,json.loads(c["原路边界局部坐标"])))
 count=0
 for y,r in sec[1:-1]:
  for x,name,z in ((INNER+.04,"连续草地",GZ),((INNER+r-.34)*.5,"连续草地",GZ),(r-.27,"路侧连续低灰石缘",CZ),(r+.04,ROAD,RZ),(r+1.,ROAD,RZ)):
   o,q=ray(s,d,x,y,.13,.3);assert o.name==(name if name==ROAD else P+name) and abs(q-z)<.0003,(x,y,o.name,q)
   count+=1
 for y in (YS-.08,YS-.35,YN+.08,YN+.35):
  for x in (INNER+.04,29.0):
   o,q=ray(s,d,x,y,.15,.3);assert not o.name.startswith(P);count+=1
 # Geometric slat tops, truly open between neighbouring verticals, and both horizontal rails.
 w=bvh(s.objects[P+"木栅竖条"]);ys=json.loads(c["木栅位置"])
 for i,y in enumerate(ys):
  r=road_edge(road,y);q,_,_,_=w.ray_cast(p(r-.40,y,.5),-Z,.4)
  assert q is not None and abs(q.z-.365)<.0005,(y,q)
  count+=1
  if i<len(ys)-1:
   t=(y+ys[i+1])*.5;r=road_edge(road,t)
   q,_,_,_=w.ray_cast(p(r-.10,t,.32),-U,.65);assert q is None,(t,q);count+=1
  for name,z in (("上横木",.265),("下横木",.165)):
   q,_,_,_=bvh(s.objects[P+name]).ray_cast(p(r-.10,y,z),-U,.65)
   assert q is not None,(name,y);count+=1
 for o in c.objects:
  bm=bmesh.new();bm.from_mesh(o.data)
  try:assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0
  finally:bm.free()
 return {"closed_new_meshes":len(c.objects),"protected_old_native_meshes":len(old),"physical_surface_and_fence_probes":count,"near_lawn_length_nominal_m":YN-YS,"actual_near_wood_posts":len(ys),"actual_grass_top_area_m2":round(sum((b[0]-a[0])*((a[1]+b[1])/2-.34-INNER) for a,b in zip(sec,sec[1:])),4)}
