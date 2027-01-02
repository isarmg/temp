"""Two independent ground views support Leiyuan's separate blue-green shade roof.
Shape and pose are a conservative visual estimate, not engineering drawings."""
import math,bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_dorm9_se_lower2025 import satellite_overlay
GROUP="磊园 · 黄廊北端独立蓝亭"
NAMES=("磊园独立蓝亭 · 小型石铺底面","磊园独立蓝亭 · 锥形蓝绿顶","磊园独立蓝亭 · 扇形银青撑杆")
TAG="leiyuan_blue_pavilion_20270102"
GRASS="冬日广场 · 原边界草皮";OLD="磊园中部 · 连续可编辑石铺步道及廊基"
SAT="S2B_50TMK_20260923_0_L2A"
SRC="https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/"
SOURCE=SRC+"63820836/imgs/mobile_b.jpg；"+SRC+"63820837/imgs/mobile_b.jpg；"+SRC+"63820835/imgs/mobile_l.jpg"
X,Y=67.3,100.2;R=2.0;PR=1.85;EAVE=2.62;PEAK=3.60;PAD=.065;BED=.0235
ANG=[math.tau*i/8+math.pi/8 for i in range(8)]
def ring(r,z):return [(X+r*math.cos(a),Y+r*math.sin(a),z)for a in ANG]
class Geo:
 def __init__(self):self.v=[];self.f=[]
 def prism(self,lower,upper):
  n=len(lower);i=len(self.v);self.v+=lower+upper
  self.f.extend((tuple(i+j for j in reversed(range(n))),tuple(i+n+j for j in range(n))))
  self.f.extend((i+j,i+(j+1)%n,i+n+(j+1)%n,i+n+j)for j in range(n))
 def tube(self,centers,r=.036,n=10):
  # Continuous capped curved tube, separate physical stock pieces.
  points=[Vector(p)for p in centers];i=len(self.v)
  for j,p in enumerate(points):
   a=(points[min(j+1,len(points)-1)]-points[max(0,j-1)]).normalized()
   pivot=Vector((1,0,0)) if abs(a.x)<.85 else Vector((0,1,0))
   u=a.cross(pivot).normalized();v=a.cross(u).normalized()
   self.v.extend(tuple(p+r*(math.cos(math.tau*k/n)*u+math.sin(math.tau*k/n)*v))for k in range(n))
  self.f.append(tuple(i+j for j in reversed(range(n))))
  for j in range(len(points)-1):
   for k in range(n):
    a=i+j*n+k;b=i+j*n+(k+1)%n;self.f.append((a,b,b+n,a+n))
  e=i+(len(points)-1)*n;self.f.append(tuple(e+k for k in range(n)))
def geometry():
 f,r,st=Geo(),Geo(),Geo();f.prism(ring(PR,BED),ring(PR,PAD))
 r.v=ring(R,EAVE)+[(X,Y,PEAK)]+ring(R,EAVE-.032)+[(X,Y,PEAK-.032)]
 r.f=[(i,(i+1)%8,8)for i in range(8)]+[(9+(i+1)%8,9+i,17)for i in range(8)]+[(i,9+i,9+(i+1)%8,(i+1)%8)for i in range(8)]
 # Visible fan-form support simplified as four inclined members and a narrow
 # central spine; member count is an approximation of occluded structure.
 st.tube([(X,Y,PAD),(X,Y,2.45),(X,Y,3.57)],.048,12)
 for a in ANG[::2]:
  p=[]
  for rr,z in ((.20,PAD),(.24,.45),(.40,1.15),(.76,1.92),(1.18,2.40),(1.60,2.81)):
   p.append((X+rr*math.cos(a),Y+rr*math.sin(a),z))
  st.tube(p,.038,10)
 return f,r,st
def tree(o,dg):
 e=o.evaluated_get(dg)
 return BVHTree.FromPolygons([e.matrix_world@v.co for v in e.data.vertices],[tuple(p.vertices)for p in e.data.polygons])
def plane_poly():
 return [(p[0],p[1])for p in ring(PR,0)]
def inside(x,y):
 p=plane_poly();return sum((a[1]>y)!=(b[1]>y) and x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0] for a,b in zip(p,p[1:]+p[:1]))%2==1
def samples():
 for i in range(37):
  for j in range(37):
   x=X-1.8+i*.10;y=Y-1.8+j*.10
   if inside(x,y):yield x,y
def pre(s):
 old=s.objects[OLD];assert old.type=="MESH" and min((old.matrix_world@v.co-Vector((65.30,98.90,.065))).length for v in old.data.vertices)<.0002
 grass=s.objects[GRASS];dg=bpy.context.evaluated_depsgraph_get();g=tree(grass,dg);n=0
 for x,y in samples():
  q=g.ray_cast(Vector((x,y,.25)),Vector((0,0,-1)),.4)[0]
  assert q is not None and abs(q.z-.024)<.00015,(x,y,q);n+=1
 return n
def mat(name,c,rough,metal=0.):
 m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*c,1)
 p=m.node_tree.nodes["Principled BSDF"];p.inputs["Base Color"].default_value=(*c,1);p.inputs["Roughness"].default_value=rough;p.inputs["Metallic"].default_value=metal
 return m
def apply(s):
 assert bpy.data.collections.get(GROUP) is None;pre(s)
 c=bpy.data.collections.new(GROUP);s.collection.children.link(c);c["依据"]=SOURCE;c["限制"]="2023三站同一蓝绿亭顶，两个独立机位估配范围内避让原物理树。仅可见外形，撑杆和顶面分片为概括，不宣称建造尺寸或用途。"
 mats=(s.objects[OLD].data.materials[0],mat(NAMES[1]+"材质",(.05,.22,.29),.65),mat(NAMES[2]+"材质",(.31,.51,.51),.62,.25))
 for name,g,m in zip(NAMES,geometry(),mats):
  me=bpy.data.meshes.new(name);me.from_pydata(g.v,[],g.f);me.update();o=bpy.data.objects.new(name,me);c.objects.link(o);me.materials.append(m);o[TAG]=True;o["依据"]=SOURCE
 bpy.context.view_layer.update();return check(s)
def check(s):
 n=pre(s);c=bpy.data.collections[GROUP];assert {o.name for o in c.objects}==set(NAMES);obs=[s.objects[k]for k in NAMES];gs=geometry();dg=bpy.context.evaluated_depsgraph_get();ts=[]
 for o,g in zip(obs,gs):
  assert o.get(TAG) and o.visible_get() and len(o.data.vertices)==len(g.v)
  assert all((o.matrix_world@q.co-Vector(p)).length<.0001 for p,q in zip(g.v,o.data.vertices))
  bm=bmesh.new();bm.from_mesh(o.data)
  try:assert all(e.is_manifold for e in bm.edges)and bm.calc_volume(signed=True)>0
  finally:bm.free()
  ts.append(tree(o,dg))
 # Real pad surface, no placement pretending a rendered proxy is geometry.
 pad=roof=control=support=0
 for x,y in samples():
  if min(math.hypot(x-X,y-Y),*(math.hypot(x-X-.20*math.cos(a),y-Y-.20*math.sin(a))for a in ANG[::2]))<.14:continue
  h,q,_,_,o,_=s.ray_cast(dg,Vector((x,y,.25)),Vector((0,0,-1)),distance=.25)
  assert h and o==obs[0] and abs(q.z-PAD)<.00015,(x,y,o.name if h else None);pad+=1
 for a in ANG:
  for rr in (.20,.7,1.3,1.75):
   x,y=X+rr*math.cos(a),Y+rr*math.sin(a)
   h=ts[1].ray_cast(Vector((x,y,4.)),Vector((0,0,-1)),2.)[0];expect=PEAK-(PEAK-EAVE)*rr/R
   assert h and abs(h.z-expect)<.0002,(h,expect);roof+=1
 for rr,z in ((.24,.45),(.40,1.15),(.76,1.92),(1.18,2.40)):
  for a in ANG[::2]:
   p=Vector((X+rr*math.cos(a),Y+rr*math.sin(a),z));nrm=Vector((-math.sin(a),math.cos(a),0))
   h=ts[2].ray_cast(p+nrm*.20,-nrm,.4)[0];assert h and abs((h-p).length-.038)<.011,(p,h);support+=1
 for x,y in ((X-2.12,Y),(X+2.12,Y),(X,Y-2.12),(X,Y+2.12)):
  h=ts[0].ray_cast(Vector((x,y,.25)),Vector((0,0,-1)),.25)[0];assert h is None;control+=1
 near=seat=refs=0
 for o,t,g in zip(obs,ts,gs):
  lo=[min(p[k]for p in g.v)for k in range(3)];hi=[max(p[k]for p in g.v)for k in range(3)]
  for old in s.objects:
   if old in obs or old.type!="MESH"or old.hide_render or old.hide_viewport:continue
   bb=[old.matrix_world@Vector(q)for q in old.bound_box]
   if any(max(q[k]for q in bb)<lo[k]or min(q[k]for q in bb)>hi[k]for k in range(3)):continue
   if old.name==SAT:assert satellite_overlay(old);refs+=1;continue
   ov=t.overlap(tree(old,dg))
   if old.name==GRASS and o==obs[0]:assert all(abs((old.matrix_world@v.co).z-.024)<.00015 for v in old.data.vertices);seat+=1
   else:assert not ov,(o.name,old.name,len(ov));near+=1
 assert seat==1 and not ts[0].overlap(ts[1])
 # Intended connections only: physical support feet at pad top and the steel
 # tips inside the blue roof's thin shell, cannot touch old objects.
 roof_joint=ts[1].overlap(ts[2]);assert roof_joint
 for ia,ib in roof_joint:
  assert min(obs[2].data.vertices[k].co.z for k in obs[2].data.polygons[ib].vertices)>2.35
 return {"new_meshes":3,"nominal_canopy_diameter_m":R*2,"nominal_height_m":PEAK-PAD,"actual_grass_rays":n,"actual_pad_scene_rays":pad,"roof_surface_probes":roof,"physical_support_probes":support,"outside_control_rays":control,"ordinary_neighbor_checks":near,"exact_grass_contact":seat,"reference_pairs":refs,"physical_roof_support_pairs":len(roof_joint)}
