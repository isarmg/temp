"""Visible outer red sports surface between west track and B095; no survey claim."""
import json, hashlib, struct, math
import bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_dorm9_se_lower2025 import satellite_overlay
from refine_scope_correction import inside

GROUP="西运动场 · 看台前连续红色外侧铺面"
NAME="西场 · 看台前红胶连接面"
TRACK="西场 · 不压原球场的连续橡胶跑道"
BASE="OSM 校园地表"
LINE="西场 · 环形白分道线 09"
ROOT="B095 · 未标名建筑 · w1046049776"
SOURCE="校方2023全景 69066372/f、69066373/r,b、69066374/b；按旧实体边界配准"
Y0,Y1=-44.,37.
TOP=.060
BOTTOM=-.027

def mesh_signature(o):
 h=hashlib.sha256()
 for v in o.data.vertices:h.update(struct.pack('<3f',*v.co))
 for p in o.data.polygons:h.update(struct.pack('<I',len(p.vertices)));h.update(struct.pack('<'+'I'*len(p.vertices),*p.vertices))
 return [o.parent.name if o.parent else '',[round(x,6) for row in o.matrix_world for x in row],h.hexdigest(),[m.name for m in o.data.materials]]

def top_edges(o,z):
 p=[o.matrix_world@v.co for v in o.data.vertices]
 return [(p[e.vertices[0]],p[e.vertices[1]]) for e in o.data.edges if all(abs(p[i].z-z)<.0002 for i in e.vertices)]
def extreme(edges,y,fun):
 xs=[a.x+(b.x-a.x)*(y-a.y)/(b.y-a.y) for a,b in edges if abs(a.y-b.y)>1e-7 and min(a.y,b.y)-1e-6<=y<=max(a.y,b.y)+1e-6]
 assert xs,y
 return fun(xs)
def boundaries(scene):
 r,t=scene.objects[ROOT],scene.objects[TRACK]
 assert r.get("档案编号")=="B095" and r.get("地图ID")=="w1046049776"
 assert len(t.data.vertices)==808
 er,et=top_edges(r,.55),top_edges(t,TOP)
 ys=sorted(set([Y0,Y1]+[round(p.y,6)for edges in (er,et)for a,b in edges for p in(a,b)if Y0<p.y<Y1]))
 def width(y):
  l=extreme(er,y,max)+.006;rr=extreme(et,y,min)
  assert 4.<rr-l<7.5,(y,l,rr)
  return l,rr
 return ys,[width(y)for y in ys],width
def probes(ys,width):
 for j in range(162):
  y=Y0+(j+.5)*(Y1-Y0)/162
  a,b=width(y)
  for k in range(10):
   yield a+(b-a)*(k+.5)/10,y
def ray(scene,x,y,z=.22):
 h,p,_,_,o,_=scene.ray_cast(bpy.context.evaluated_depsgraph_get(),Vector((x,y,z)),Vector((0,0,-1)),distance=.30)
 return (o.name,round(p.z,5))if h else None
def bv(o,dg):return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(p.vertices)for p in o.data.polygons],all_triangles=False)
def local_old(scene,poly):
 lo=[min(p[i]for p in poly)for i in range(2)];hi=[max(p[i]for p in poly)for i in range(2)]
 for o in scene.objects:
  if o.type!="MESH" or o.name in (BASE,TRACK,LINE,NAME) or o.hide_render or o.hide_viewport or o.hide_get() or (o.name=="S2B_50TMK_20260923_0_L2A" and satellite_overlay(o)):continue
  v=[o.matrix_world@Vector(p)for p in o.bound_box];a=[min(q[i]for q in v)for i in range(3)];b=[max(q[i]for q in v)for i in range(3)]
  if a[0]<=hi[0]and b[0]>=lo[0]and a[1]<=hi[1]and b[1]>=lo[1]and a[2]<=TOP+.001 and b[2]>=BOTTOM-.001:yield o
def apply(scene,data):
 assert GROUP not in bpy.data.collections
 ys,bounds,width=boundaries(scene)
 poly=[(a,y)for y,(a,b)in zip(ys,bounds)]+[(b,y)for y,(a,b)in reversed(list(zip(ys,bounds)))]
 assert all(inside(Vector((x,y,TOP)))for x,y in poly)
 ground=list(probes(ys,width))
 old=[ray(scene,x,y)for x,y in ground];assert all(h==(BASE,-.02) for h in old),next(((p,h)for p,h in zip(ground,old)if h!=(BASE,-.02)),None)
 protect=[scene.objects[n]for n in (ROOT,TRACK,LINE,BASE)]+[o for o in scene.objects if o.type=="MESH" and o.parent==scene.objects[ROOT]]
 sig={o.name:mesh_signature(o)for o in protect}
 col=bpy.data.collections.new(GROUP);scene.collection.children.link(col)
 col["实景"]=SOURCE;col["范围"]="仅西外侧已证直段；保留旧白线/台基/楼梯和原环；估配，不外推弯道或赛事标线。"
 n=len(poly);v=[(x,y,z)for z in(TOP,BOTTOM)for x,y in poly];f=[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n)for i in range(n)]
 m=bpy.data.meshes.new(NAME);m.from_pydata(v,[],f);m.update()
 bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(m);bm.free();m.update()
 obj=bpy.data.objects.new(NAME,m);col.objects.link(obj);obj.data.materials.append(scene.objects[TRACK].data.materials[0])
 col["保留签名"]=json.dumps(sig,ensure_ascii=False);col["原承托数量"]=len(old);bpy.context.view_layer.update()
 return check(scene,data)
def check(scene,data):
 col=bpy.data.collections[GROUP];obj=scene.objects[NAME]
 assert col["实景"]==SOURCE and obj.data.materials[0]==scene.objects[TRACK].data.materials[0]
 assert len(col.objects)==1 and obj.type=="MESH" and not obj.library and not obj.hide_render
 for name,sig in json.loads(col["保留签名"]).items():assert mesh_signature(scene.objects[name])==sig,name
 bm=bmesh.new();bm.from_mesh(obj.data);assert all(e.is_manifold for e in bm.edges);vol=bm.calc_volume(signed=True);assert vol>0;bm.free()
 ys,bounds,width=boundaries(scene);dg=bpy.context.evaluated_depsgraph_get()
 p=[(v.co.x,v.co.y)for v in obj.data.vertices if abs(v.co.z-TOP)<.0001]
 new=bv(obj,dg);tested=0
 for o in local_old(scene,p):
  assert not new.overlap(bv(o,dg)),o.name
  tested+=1
 q=list(probes(ys,width));assert col["原承托数量"]==len(q)
 for x,y in q:assert ray(scene,x,y)==(NAME,TOP),(x,y,ray(scene,x,y))
 for j in range(81):
  y=Y0+j+.5;a,b=width(y)
  for x,expected in[(a-.03,ROOT),(a+.03,NAME),(b-.1,NAME),(b+.1,TRACK)]:
   h=ray(scene,x,y,z=.8 if expected==ROOT else .22)
   # Base top on the west of the slab, with near-ground wall/step sitting there.
   assert h and (h[0]==expected or expected==ROOT and (h[0] in ("台下近地灰踢面","台前侧向楼梯 · 实体梯级"))),(x,y,expected,h)
 for y in(Y0-.25,Y1+.25):
  a,b=width(max(Y0,min(Y1,y)));assert ray(scene,(a+b)/2,y)==(BASE,-.02)
 result={"surface":NAME,"area_m2":vol/(TOP-BOTTOM),"length_m":Y1-Y0,"old_support_rays":len(q),"new_rays":len(q),"seam_rays":324,"nearby_old_meshes":tested,"protected_meshes":len(json.loads(col["保留签名"]))}
 print(result,flush=True);return result
