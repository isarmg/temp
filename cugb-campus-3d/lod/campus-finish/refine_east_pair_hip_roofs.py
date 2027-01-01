"""B059/B064: L-shaped hipped slate roofs from 4 aerial versions and 2026 ground photo."""
import bpy,bmesh,math,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
COL='东1东2 · L形四坡屋面'
MARK='东1东2 L形四坡屋面实景'
# Ordered outer long eave from west to east, east wing outer end, then return.
SPECS={
 'B059':('w743552440',[(58.333,260.257),(113.132,261.928),(113.828,239.402),(98.926,238.946),(98.699,246.395),(58.794,245.18)],3.10),
 'B064':('w980542745',[(62.099,202.533),(116.9,203.427),(116.525,226.628),(102.564,226.398),(102.717,217.062),(86.938,216.801),(61.868,216.387)],2.90)}
EAVE_OVER=.20
UP=Vector((0,0,1))
def sig(o):
 return hashlib.sha256(str((tuple(tuple(v.co) for v in o.data.vertices),tuple(tuple(f.vertices) for f in o.data.polygons),tuple(tuple(a) for a in o.matrix_world))).encode()).hexdigest()
def frame(scene,layers,code):
 key,raw,rise=SPECS[code];root,=[o for o in scene.objects if o.get('档案编号')==code and o.get('地图ID')==key]
 row,=[r for r in layers['buildings'] if r['archive_code']==code and r['key']==key]
 assert set(map(tuple,row['polygon'][0]))==set(raw) and len(root.data.vertices)==2*len(raw)
 xy=[root.matrix_world@v.co for v in root.data.vertices];top=max(q.z for q in xy);assert abs(top-9.84)<.002 and abs(min(q.z for q in xy)+.027)<.002
 P=[Vector((*q,0)) for q in raw];t=(P[1]-P[0]).normalized()
 n=Vector((t.y,-t.x,0)) if code=='B059' else Vector((-t.y,t.x,0))
 L=(P[1]-P[0]).length;D=(P[-1]-P[0]).dot(n);W=(P[2]-P[3]).dot(t);Y=(P[2]-P[1]).dot(n)
 assert 54<L<55 and 13<D<16 and 13<W<16 and 22<Y<24
 R=[P[0]+D/2*t+D/2*n,P[1]-W/2*t+D/2*n,P[2]-W/2*t-W/2*n]
 return root,P,R,top,rise,t,n,L,D,W,Y
def cross(a,b):return a.x*b.y-a.y*b.x
def offset(P,d):
 area=sum(cross(a,b) for a,b in zip(P,P[1:]+P[:1]));sign=1 if area>0 else -1;out=[]
 for i,p in enumerate(P):
  a=(p-P[i-1]).normalized();b=(P[(i+1)%len(P)]-p).normalized();na=sign*Vector((a.y,-a.x,0));nb=sign*Vector((b.y,-b.x,0))
  if abs(cross(a,b))<1e-5:q=p+d*(na+nb).normalized()
  else:
   # intersection of two outward-offset edge lines (retains reentrant L).
   qa=p+d*na;qb=p+d*nb;q=qa+a*(cross(qb-qa,b)/cross(a,b))
  assert (q-p).length<.35;out.append(q)
 return out
def mat(name,c):
 m=bpy.data.materials.new('东1东2屋面 · '+name);m.diffuse_color=(*c,1);m.use_nodes=True
 m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*c,1);return m
def make(c,code,P,R,top,rise,materials):
 Q=offset(P,EAVE_OVER);k=len(Q);w,e,s=k,k+1,k+2
 # Actual long ridge joins the east wing ridge; inner corner has a dedicated valley to e.
 tops=[(0,1,e,w),(1,2,s,e),(2,3,s),(3,4,e,s),tuple(list(range(4,k))+[w,e]),(k-1,0,w)]
 V=[tuple(q+(top+.012)*UP) for q in Q]+[tuple(q+(top+rise)*UP) for q in R]+[tuple(q+(top-.018)*UP) for q in Q]
 i0=k+3
 fs=tops+[tuple(i0+i for i in reversed(range(k)))]+[(i,(i+1)%k,i0+(i+1)%k,i0+i) for i in range(k)]
 mesh=bpy.data.meshes.new(code+' · 实景L形斜屋面闭合体');mesh.from_pydata(V,[],fs);mesh.update()
 for m in materials:mesh.materials.append(m)
 for i,f in enumerate(mesh.polygons):f.material_index=(0,1,0,1,0,1)[i] if i<6 else 2
 bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(mesh);bm.free()
 o=bpy.data.objects.new(mesh.name,mesh);c.objects.link(o);o[MARK]=code
 o['说明']='2026新通道照片直接证实灰色坡面；四期航空影像确认L主脊、翼脊、斜髋及折谷。名义坡高非测绘，保持原三层檐高。'
 return o
def apply_east_pair_hip_roofs(scene,parent,layers):
 bpy.context.view_layer.update();assert COL not in bpy.data.collections
 c=bpy.data.collections.new(COL);(parent or scene.collection).children.link(c)
 c['来源']='https://hqjt.cugb.edu.cn/upload/resources/image/2026/09/08/314475.jpg ; Wayback 34007/41468/49999/12718 z19 tile 198501–198502/431578–431579'
 c['范围']='只新增东1/东2两独立L形四坡屋面；原根足迹、屋檐、全立面、地表、两侧院坪及已拆平房均不改。'
 ms=[mat('灰蓝瓦面',(.22,.245,.26)),mat('稍深灰蓝瓦面',(.195,.218,.236)),mat('檐底深灰',(.125,.14,.15))]
 for code in SPECS:
  root,P,R,top,rise,*_=frame(scene,layers,code);c[code+'原根']=sig(root);make(c,code,P,R,top,rise,ms)
 bpy.context.view_layer.update();return check_east_pair_hip_roofs(scene,layers)
def inside(P,p):
 x,y=p.x,p.y;ans=False
 for a,b in zip(P,P[1:]+P[:1]):
  if (a.y>y)!=(b.y>y) and x<(b.x-a.x)*(y-a.y)/(b.y-a.y)+a.x:ans=not ans
 return ans
def check_east_pair_hip_roofs(scene,layers):
 bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();c=bpy.data.collections[COL];assert len(c.objects)==2
 out={}
 for code in SPECS:
  root,P,R,top,rise,t,n,L,D,W,Y=frame(scene,layers,code);assert sig(root)==c[code+'原根']
  o,=[o for o in c.objects if o.get(MARK)==code]
  assert not o.parent and not o.hide_render and not o.hide_viewport
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume()>500;bm.free()
  assert len(o.data.polygons)==len(P)+7
  roof=BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(f.vertices) for f in o.data.polygons])
  assert abs(max(v.co.z for v in o.data.vertices)-top-rise)<.002
  # Confirm all 3 ridge points and hip/valley topology.
  for q in R:
   hit,*_=roof.ray_cast(q+(top+rise+.4)*UP,-UP,1)
   assert hit and abs(hit.z-top-rise)<.005
  count=actual=neg=0
  # Independent regular points verify continuous coverage of both wings; compare upper face to physical root plane.
  for i in range(1,28):
   for j in range(1,13):
    u=L*i/28;v=Y*j/13;q=P[0]+u*t+v*n
    if not inside(P,q):continue
    hit,*_=roof.ray_cast(q+(top+rise+.4)*UP,-UP,rise+1)
    assert hit and hit.z>top+.012 and hit.z<=top+rise+.003,(code,u,v,hit);count+=1
    if i%3==0 and j%2==0 and .4<v<Y-.4:
     ok,h,_,_,ob,_=scene.ray_cast(dg,hit+.06*UP,-UP,distance=.10)
     assert ok and ob==o and abs(h.z-hit.z)<.002,(code,u,v,ob.name if ob else None);actual+=1
  for u in (3,10,20,30,L-W-2):
   for v in (D+1.1,(D+Y)/2,Y-.8):
    q=P[0]+u*t+v*n;h,*_=roof.ray_cast(q+(top+rise+.4)*UP,-UP,rise+1)
    assert h is None,(code,u,v,h);neg+=1
  out[code]=dict(nominal_eave=round(top,3),nominal_rise=rise,nominal_peak=round(top+rise,3),root_footprint=len(P),mesh_faces=len(o.data.polygons),actual_scene_roof_probes=actual,dense_BVH_cover=count,negative_notch=neg,crest_points=3)
 return out
