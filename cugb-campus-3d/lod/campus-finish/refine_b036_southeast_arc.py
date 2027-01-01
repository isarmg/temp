"""Re-register southeast arcade and east low façade using OSM footprint and official ground photographs."""
import ast,math
import bpy,bmesh
from mathutils import Vector
from refine_b036_glass_core2026 import (A,U,N,Z,p,Boxes,mat,glass,red_panels,signature,matrix_signature,bvh,scene_ray,local,OWNER,ROOF,FLOOR)
COL='B036 · 东南弧廊与东侧低窗翼实景配准'
ARCHIVE='B036 · 原东南直边误配弧廊可恢复档案'
PREFIX='B036东南复位 · '
OLD=('餐饮楼弧面玻璃 · 上部连续浅石弧面','东南弧廊 · 后退暖石围护','东南弧廊 · 三道连续石阶','东南弧廊 · 三根圆柱','东弧段 · 深窗洞','东弧段 · 可编辑玻璃窗分樘','东弧段 · 窗扇分户立框','东弧段 · 浅窗条与提梁','东弧段 · 深灰反光带','东弧段 · 淡暖水平石带')
C=Vector((-66.76757073,184.68529575,0))
THETA0=-110.5;THETA1=-10.5
COL_ANGLES=(-93.,-59.,-25.)
R=15.9736201
SRC='校方全景106/l、107/l及103/f；校方2025-09-26与2026-05-15；2026-01-11航影和OSM w627109330。名义拟合，非实测。'
def theta(t):return math.radians(t)
def direction(t):return Vector((math.cos(theta(t)),math.sin(theta(t)),0))
def radius(t):return R+ max(0,min(1,(-77-t)/41))*.79
def ap(t,d,z):return C+direction(t)*(radius(t)+d)+Z*z
class Arc:
 def __init__(self,collection):self.c=collection;self.groups={}
 def add(self,name,m,verts,faces):
  v,f=self.groups.setdefault((name,m),([],[]));k=len(v);v.extend(verts);f.extend(tuple(i+k for i in face) for face in faces)
 def strip(self,name,m,t0,t1,d0,d1,z0,z1):
  # 2.5-degree maximum chords, local end faces shared, not loose tile splinters.
  n=max(1,math.ceil((t1-t0)/2.5));ts=[t0+(t1-t0)*i/n for i in range(n+1)]
  vs=[ap(t,d,z)for t in ts for d,z in ((d0,z0),(d1,z0),(d1,z1),(d0,z1))]
  fs=[(3,2,1,0)]+[(4*n,4*n+1,4*n+2,4*n+3)]
  for j in range(n):
   for i in range(4):fs.append((j*4+i,j*4+(i+1)%4,(j+1)*4+(i+1)%4,(j+1)*4+i))
  self.add(name,m,vs,fs)
 def cyl(self,name,m,t,d,z0,z1,r):
  pt=ap(t,d,0);n=28;vs=[pt+Vector((r*math.cos(i*2*math.pi/n),r*math.sin(i*2*math.pi/n),z))for z in(z0,z1)for i in range(n)]
  fs=[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n)for i in range(n)]
  self.add(name,m,vs,fs)
 def flush(self):
  out=[]
  for (name,m),(vs,fs)in self.groups.items():
   me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs);me.update()
   bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0;bm.to_mesh(me);bm.free()
   ob=bpy.data.objects.new(name,me);self.c.objects.link(ob);me.materials.append(m);ob['实景来源']=SRC;out.append(ob)
  return out
def build(c):
 oldmat=lambda name:bpy.data.objects[name].data.materials[0]
 stone=oldmat(OLD[0]);step=oldmat(OLD[2]);column=oldmat(OLD[3]);trim=oldmat(OLD[6])
 dark=mat('复位弧廊 · 深灰窗洞与下层阴影',(.035,.043,.042),.81)
 g=glass('复位低段 · 蓝青反射玻璃',(.115,.24,.32)); red=red_panels('复位低段 · 暖红瓷板',(.35,.16,.125))
 frame=mat('复位低段 · 深灰金属框',(.045,.055,.06),.56,.25)
 alum=mat('复位红窗盒 · 暖灰铝百叶',(.38,.39,.38),.58,.20)
 ar=Arc(c);t0,t1=THETA0,THETA1
 for lo,hi in ((3.51,5.11),(6.65,8.56),(10.10,12.12),(13.66,15.15)):
  ar.strip(PREFIX+'曲面上部连续浅石罩面',stone,t0,t1,.78,1.28,lo,hi)
 for a,b in ((t0,t0+.8),(t1-.8,t1)):
  ar.strip(PREFIX+'上下石带两端实体竖返',stone,a,b,.78,1.28,3.51,15.15)
 ar.strip(PREFIX+'后退暖石围护',stone,t0,t1,.08,.23,.25,3.51)
 for i in range(3):
  ar.strip(PREFIX+'三阶整体石踏步',step,t0,t1,.08,1.98-i*.23,.115*i,.115*(i+1))
 for t in COL_ANGLES:ar.cyl(PREFIX+'三根圆柱',column,t,.99,.345,3.528,.265)
 # Three visibly separated glass rows; continuous band and 15 approximate
 # glazing subdivisions. Do not model unconfirmed recessed doors or kiosks.
 for z in (5.87,9.32,12.88):
  ar.strip(PREFIX+'三道连续深色窗带',dark,t0+.8,t1-.8,.92,.99,z-.76,z+.78)
  for j in range(15):
   a=t0+.8+(t1-t0-1.6)*j/15;b=t0+.8+(t1-t0-1.6)*(j+1)/15
   ar.strip(PREFIX+'三排独立玻璃窗扇',g,a+.12,b-.12,.99,1.035,z-.70,z+.71)
   ar.strip(PREFIX+'分樘金属窗框',trim,a-.10,a+.10,.99,1.09,z-.74,z+.76)
  for zz in(z-.72,z+.72):ar.strip(PREFIX+'弧窗上下连续金属沿',trim,t0+.8,t1-.8,.99,1.10,zz-.035,zz+.035)
 # No raised decorative belts: the four unbroken pale bands above are the photographed stone skin.
 objs=ar.flush()
 b=Boxes(c)
 # 2026 aerial relative positions: red box south of lower glass wing.
 # Fit only clear exterior zones, retain 10 cm separation from tall core.
 for u0,u1,d1,h,name in ((.35,6.80,3.78,11.76,'低红横窗盒'),(6.95,13.88,4.17,12.08,'低蓝玻璃翼')):
  b.box(PREFIX+name+'封闭围护内芯',dark,u0,u1,.025,d1,.23,h)
  b.box(PREFIX+name+'低灰石基脚',step,u0,u1,1.47,d1+.02,-.025,.231)
  b.box(PREFIX+name+'深灰屋面檐帽',frame,u0-.035,u1+.035,.015,d1+.16,h-.035,h+.11)
  b.box(PREFIX+name+'红色南回面',red,u0,u0+.06,.02,d1,.23,h)
  b.box(PREFIX+name+'红色北回面',red,u1-.06,u1,.02,d1,.23,h)
  if '红横窗' in name:
   a,c1=u0+.58,u1-.58;n=5
   for lo,hi in ((1.1,2.94),(4.54,5.99),(7.62,9.97)):
    for i in range(n):
     e=a+(c1-a)*i/n;f=a+(c1-a)*(i+1)/n
     b.box(PREFIX+'低红盒三排青灰横窗',g,e+.033,f-.033,d1+.015,d1+.065,lo+.035,hi-.035)
     b.box(PREFIX+'低红盒横窗竖梃',frame,e-.035,e+.035,d1+.025,d1+.12,lo,hi)
    for z in(lo,hi):b.box(PREFIX+'低红盒横窗横梃',frame,a,c1,d1+.02,d1+.11,z-.035,z+.035)
   for lo,hi in ((.23,1.1),(2.94,4.54),(5.99,7.62),(9.97,h)):
    b.box(PREFIX+'低红盒红窗裙',red,a,c1,d1,d1+.075,lo,hi)
   for u in(u0+.27,u1-.27):
    b.box(PREFIX+'低红盒银灰立边',alum,u-.27,u+.27,d1,d1+.055,.23,h)
    for j in range(39):b.box(PREFIX+'低红盒银灰百叶',alum,u-.27,u+.27,d1+.055,d1+.12,.27+j*.285,.335+j*.285)
  else:
   mid=u0+(u1-u0)*.43; banks=((u0+.53,mid-.28,2),(mid+.28,u1-.52,3))
   for a,c1 in ((u0,u0+.53),(mid-.28,mid+.28),(u1-.52,u1)):
    b.box(PREFIX+'低翼暖红竖板',red,a,c1,d1,d1+.085,.23,h)
   bands=(.45,1.72,3.08,4.65,6.40,7.92,9.12,10.68,11.96)
   for a,c1,n in banks:
    for i in range(n):
     e=a+(c1-a)*i/n;f=a+(c1-a)*(i+1)/n
     for lo,hi in zip(bands,bands[1:]):b.box(PREFIX+'低翼两列分格蓝玻璃',g,e+.035,f-.035,d1+.015,d1+.06,lo+.035,hi-.035)
     b.box(PREFIX+'低翼竖向铝梃',frame,e-.035,e+.035,d1+.02,d1+.11,bands[0],bands[-1])
    b.box(PREFIX+'低翼竖向铝梃',frame,c1-.035,c1+.035,d1+.02,d1+.11,bands[0],bands[-1])
    for z in bands:b.box(PREFIX+'低翼横向铝梃',frame,a,c1,d1+.02,d1+.105,z-.035,z+.035)
    b.box(PREFIX+'低翼红色下沿',red,a,c1,d1,d1+.075,.23,bands[0])
  # top of lower glass wing has visible pale original wall above it, not new extra storey
 objs+=b.flush()
 return objs

def apply(scene):
 assert COL not in bpy.data.collections and ARCHIVE not in bpy.data.collections
 bpy.context.window.scene=scene;bpy.context.view_layer.update()
 owner=scene.objects[OWNER]
 ar=bpy.data.collections.new(ARCHIVE);scene.collection.children.link(ar); prior={}
 for n in OLD:
  o=scene.objects[n];prior[n]=(signature(o),matrix_signature(o),o.users_collection[0].name)
  world=o.matrix_world.copy();ar.objects.link(o)
  for g in list(o.users_collection):
   if g!=ar:g.objects.unlink(o)
  o.parent=None;o.matrix_world=world;o.hide_render=True;o.hide_viewport=True
 ar.hide_render=True;ar.hide_viewport=True;ar['历史网格签名、世界矩阵及原归属']=repr(prior);ar['原父级']=owner.name
 c=bpy.data.collections.new(COL);scene.collection.children.link(c);c['实景依据']=SRC
 ground=[]
 for q in [ap(t,1.23,.19) for t in (-104,-90,-75,-60,-45,-30,-16)]+[p(u,2.5,.19)for u in (1.0,3.5,6.1,7.6,10.1,13.2)]:
  h,o=scene_ray(scene,q,-Z,.42);assert -.08<=h.z<=.17,(tuple(q),o.name,h.z);ground.append((tuple(q),o.name,round(h.z,6)))
 c['原地面接触记录']=repr(ground)
 build(c);bpy.context.view_layer.update();return c

def check(scene):
 bpy.context.window.scene=scene;bpy.context.view_layer.update()
 c=bpy.data.collections[COL];ar=bpy.data.collections[ARCHIVE]
 assert len(ar.objects)==len(OLD)
 for n,(sig,xform,g)in ast.literal_eval(ar['历史网格签名、世界矩阵及原归属']).items():
  o=scene.objects[n];assert signature(o)==sig and matrix_signature(o)==xform and o.hide_render and o.hide_viewport and o.parent is None
 for o in c.objects:
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges)and bm.calc_volume(signed=True)>0;bm.free()
 core=bpy.data.collections['B036 · 2025-26 东面中央蓝玻璃幕墙']
 roof=scene.objects[ROOF];floor=scene.objects[FLOOR]
 # Physically keep all verified nearby raised building structures clear.
 blockers=[roof,floor,*core.objects,scene.objects['北门 · 四级石板踏步'],scene.objects['北门 · 连续的深化基座']]
 for g in scene.collection.children_recursive:
  if g.name.startswith(('B036 餐饮中心 · 南侧西端高牌','餐饮中心东南弧廊 · 两座四球庭院灯')):
   blockers.extend(o for o in g.all_objects if o.type=='MESH' and not o.hide_render)
 for o in c.objects:
  for q in blockers:
   assert not bvh(o).overlap(bvh(q)),(o.name,q.name)
 rays=0
 def ray(q,d,dist,fragment,z=None):
  nonlocal rays
  h,o=scene_ray(scene,q,d,dist);assert o.name.startswith(PREFIX)and fragment in o.name,(fragment,o.name,tuple(h))
  if z is not None:assert abs(h.z-z)<.005,(o.name,h.z,z)
  rays+=1
 for t in COL_ANGLES:
  for i in range(8):
   # probe column bottom and step separately from outside radius.
   st=scene.objects[PREFIX+'三阶整体石踏步'];h,*_=bvh(st).ray_cast(ap(t,.99,.390)+direction(i*45)*.25,-Z,.12)
   assert h is not None and abs(h.z-.345)<.004,h;rays+=1
  ray(ap(t,.99,3.49)+direction(t)*.28,Z,.12,'曲面上部连续浅石罩面',3.51)
 for t in(-76.,-42.):
  ray(ap(t,2.8,1.55),-direction(t),3.,'后退暖石围护')
 for j in range(15):
  t=THETA0+.8+(THETA1-THETA0-1.6)*(j+.5)/15
  for z in(5.9,9.3,12.9):ray(ap(t,2.6,z),-direction(t),2,'三排独立玻璃窗扇')
 for u in(1.7,2.8,4.0,5.1):
  for z in(2.,5.2,8.7):ray(p(u,4.3,z),-N,.9,'低红盒三排青灰横窗')
 for u in(8.0,9.0,10.6,11.7,12.8):
  for z in(2.4,5.5,8.4,11.4):ray(p(u,4.5,z),-N,.8,'低翼两列分格蓝玻璃')
 for q,name,z in ast.literal_eval(c['原地面接触记录']):
  h,*_=bvh(scene.objects[name]).ray_cast(Vector(q),-Z,.42);assert h is not None and abs(h.z-z)<.0003,(q,name,h,z);rays+=1
 return {'archived_old_arc_meshes':len(ar.objects),'new_mesh_groups':len(c.objects),'rays':rays,'arc_angles_deg':[THETA0,THETA1],'low_box_span_m':[.35,6.8],'low_wing_span_m':[6.95,13.88]}
