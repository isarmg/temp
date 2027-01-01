"""B028 north external stair flight and landing, seen in 085/l and 087/f."""
import bpy,bmesh,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_dorm16_north import frame
from refine_dorm16_east_south import check as old_east_check
from refine_dorm9_se_lower2025 import satellite_overlay
GROUP='学16北侧087 · 六级外梯平台'
TAG='学16北侧087实体外梯'
P1='https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820806/imgs/mobile_f.jpg'
P2='https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820804/imgs/mobile_l.jpg'
SOURCE=P1+' ; '+P2
ROOT='B028 · 学16楼 · w361378723';GROUND='OSM 校园地表';SAT='S2B_50TMK_20260923_0_L2A'
Z=Vector((0,0,1));SFOOT=18.16;TREAD=.38;STEPS=6;SUPPER=SFOOT-TREAD*STEPS;LAND=14.22
D0=-.0005;D1=1.30;RAILD=1.22;BASE=-.0205;ZFIRST=.165;RISER=.165;TOP=ZFIRST+(STEPS-1)*RISER
NAMES=tuple('学16北侧外梯 · '+k for k in ('六级灰石阶梯梁','靠墙灰平台','浅灰圆扶手','外侧扶栏立柱'))
MATS=('学10西路107 · 连续低灰石缘','学10西路107 · 连续低灰石缘','学16 · 浅灰白铝窗框','学16 · 浅灰白铝窗框')
def height(i):return ZFIRST+RISER*i
def face(scene):
 r,w=frame(scene);assert r.name==ROOT;f=w['北面']
 assert abs(f.a.x-89.516)<.002 and abs(f.a.y-105.829)<.002 and f.length>25
 return f
def tree(o,dg=None):
 e=o.evaluated_get(dg)if dg else o
 return BVHTree.FromPolygons([e.matrix_world@v.co for v in e.data.vertices],[tuple(p.vertices)for p in e.data.polygons],all_triangles=False)
def pre(scene):
 f=face(scene);dg=bpy.context.evaluated_depsgraph_get();gt=tree(scene.objects[GROUND],dg);wt=tree(scene.objects[ROOT],dg)
 sat=scene.objects.get(SAT)
 if sat:assert satellite_overlay(sat)
 n=0
 for s in(LAND+.08,14.8,15.4,SUPPER+.1,16.6,17.3,SFOOT-.09):
  for d in(.08,.4,.8,1.20):
   h=gt.ray_cast(f.point(s,d,.3),-Z,.5)[0];assert h is not None and abs(h.z+.02)<.0001;n+=1
  for z in(.16,.52,.84,1.05):
   q=wt.ray_cast(f.point(s,1.45,z),-f.out,1.7)[0]
   assert q is not None and abs((q-f.a).dot(f.out))<.0001;n+=1
 # Independent western grass and eastern screen island must stay clear.
 west=scene.objects.get('学16北墙119 · 草地')
 if west:assert max((west.matrix_world@v.co-f.a).dot(f.u)for v in west.data.vertices)<LAND-1.4
 east=scene.objects['学16北角087 · 连续草地']
 assert min((east.matrix_world@v.co-f.a).dot(f.u)for v in east.data.vertices)>SFOOT+2.0
 return f,n
class Mesh:
 def __init__(self):self.v=[];self.f=[]
 def add(self,v,f):
  k=len(self.v);self.v.extend(v);self.f.extend(tuple(k+i for i in q)for q in f)
 def profile(self,f,poly,d0,d1):
  n=len(poly);vv=[f.point(s,d,z)for d in(d0,d1)for s,z in poly]
  self.add(vv,[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n)for i in range(n)])
 def tube(self,a,b,r=.021):
  ax=(b-a).normalized();u=ax.cross(Z)
  if u.length<.001:u=ax.cross(Vector((1,0,0)))
  u.normalize();v=ax.cross(u).normalized();n=16
  q=[p+r*(u*math.cos(i*math.tau/n)+v*math.sin(i*math.tau/n))for p in(a,b)for i in range(n)]
  self.add(q,[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n)for i in range(n)])
 def emit(self,c,name,mat):
  me=bpy.data.meshes.new(name);me.from_pydata(self.v,[],self.f);me.update()
  bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
  o=bpy.data.objects.new(name,me);c.objects.link(o);me.materials.append(mat);o[TAG]=True;o['依据']=SOURCE
  return o
def geometry(f):
 flight,landing,hand,posts=[Mesh()for _ in NAMES]
 poly=[(SFOOT,BASE),(SFOOT,ZFIRST)]
 for i in range(STEPS):
  x=SFOOT-(i+1)*TREAD;poly.append((x,height(i)))
  if i<STEPS-1:poly.append((x,height(i+1)))
 # Actual sloping underside leaves the open void, not a solid triangular plinth.
 poly.extend(((SUPPER,TOP-.205),(SFOOT-.30,BASE)))
 flight.profile(f,poly,D0,D1)
 landing.profile(f,[(LAND,TOP-.205),(SUPPER,TOP-.205),(SUPPER,TOP),(LAND,TOP)],D0,D1)
 starts=SFOOT-.14;end=SUPPER
 rail0=ZFIRST+.765;rail1=TOP+.84
 hand.tube(f.point(starts,RAILD,rail0),f.point(end,RAILD,rail1),.023)
 hand.tube(f.point(end,RAILD,rail1),f.point(LAND+.12,RAILD,rail1),.023)
 # The only confirmed outside run. No conjectural inner wall rail/door.
 locs=[]
 for i in(0,1,3,4,5):
  s=SFOOT-(i+.41)*TREAD
  h=rail0+(rail1-rail0)*(starts-s)/(starts-end)
  locs.append((s,height(i)-.001,h))
 for s in(SUPPER-.06,LAND+.70,LAND+.12):
  locs.append((s,TOP-.001,rail1))
 for s,z0,z1 in locs:posts.tube(f.point(s,RAILD,z0),f.point(s,RAILD,z1+.002),.016)
 return (flight,landing,hand,posts),locs
def apply(scene):
 assert not bpy.data.collections.get(GROUP);f,n=pre(scene)
 c=bpy.data.collections.new(GROUP);scene.collection.children.link(c)
 c['依据']=SOURCE;c['范围']='学16北墙窄窗轴东侧同一灰石外阶6级，与可见靠墙平台和外侧银栏；门被树遮，不改墙、不补洞或隐藏内侧栏。尺寸为两独立照片估配非测绘。'
 parts,locs=geometry(f)
 for p,name,m in zip(parts,NAMES,MATS):p.emit(c,name,bpy.data.materials[m])
 bpy.context.view_layer.update();return check(scene)
def check(scene):
 f,n=pre(scene);c=bpy.data.collections[GROUP];assert {o.name for o in c.objects}==set(NAMES);dg=bpy.context.evaluated_depsgraph_get()
 parts,locs=geometry(f);trees=[]
 for name,p in zip(NAMES,parts):
  o=scene.objects[name];assert o.get(TAG) and o.visible_get() and len(o.data.vertices)==len(p.v)
  assert all((o.matrix_world@v.co-q).length<.00011 for v,q in zip(o.data.vertices,p.v))
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges)and bm.calc_volume(signed=True)>0;bm.free();trees.append(tree(o,dg))
 actual=0
 def tread(s,d,z,idx):
  nonlocal actual
  a=f.point(s,d,.29 if z<.32 else 2.1)
  p=trees[idx].ray_cast(a,-Z,2.5)[0];assert p is not None and abs(p.z-z)<.0002
  yes,q,_,_,o,_=scene.ray_cast(dg,a,-Z,distance=2.5)
  assert yes and o.name==NAMES[idx] and abs(q.z-z)<.0002,(s,d,z,o.name if yes else None)
  actual+=2
 for i in range(STEPS):
  for dx in(.10,.27):
   for d in(.20,.65,.99):tread(SFOOT-i*TREAD-dx,d,height(i),0)
  # explicit vertical riser at each front surface, rather than cosmetic lines
  s=SFOOT-i*TREAD;z0=BASE if i==0 else height(i-1)
  for d in(.35,.85):
   q=trees[0].ray_cast(f.point(s+.07,d,(z0+height(i))/2),-f.u,.17)[0]
   assert q is not None and abs((q-f.a).dot(f.u)-s)<.0002;actual+=1
 for s in(LAND+.08,LAND+.42,(LAND+SUPPER)/2,SUPPER-.08):
  for d in(.20,.65,.99):tread(s,d,TOP,1)
 # Below raised landing and upper flight the air is still open; original wall
 # remains backing at d=0 and the unknown door is untouched.
 for s in(LAND+.15,LAND+.70,SUPPER-.08,SUPPER+.19):
  q=f.point(s,1.45,.37)
  assert all(t.ray_cast(q,-f.out,1.2)[0]is None for t in trees);actual+=4
 for s,z0,z1 in locs:
  q=trees[3].ray_cast(f.point(s,1.4,(z0+z1)/2),-f.out,.3)[0]
  assert q is not None and abs((q-f.a).dot(f.out)-(RAILD+.016))<.0015;actual+=1
 # Check physical connections of post feet and top rail segments.
 for s,z0,z1 in locs:
  j=0 if s>SUPPER else 1
  p=trees[j].ray_cast(f.point(s,RAILD,z0+.08),-Z,.14)[0]
  assert p is not None and abs(p.z-z0-.001)<.0003;actual+=1
  q=trees[2].ray_cast(f.point(s,1.42,z1),-f.out,.30)[0]
  assert q is not None;actual+=1
 # Existing blank backing controls at heights used by old north verifier.
 for s in (16.2,19.5,21.9,24.4):
  for z in(1.8,7.75,14.2):
   ok,p,_,_,o,_=scene.ray_cast(dg,f.point(s,.92,z),-f.out,distance=1.15)
   assert ok and o.name==ROOT and abs((p-f.a).dot(f.out))<.001;actual+=1
 hitwall=hitground=ignored=collisions=0
 for o in scene.objects:
  if o.type!='MESH' or o.get(TAG) or o.hide_render or o.hide_viewport:continue
  bb=[o.matrix_world@Vector(q)for q in o.bound_box]
  for i,(name,p)in enumerate(zip(NAMES,parts)):
   if any(max(q[k]for q in bb)<min(q[k]for q in p.v)or min(q[k]for q in bb)>max(q[k]for q in p.v)for k in range(3)):continue
   if o.name==SAT:assert satellite_overlay(o);ignored+=1;continue
   x=trees[i].overlap(tree(o,dg))
   if o.name==ROOT and i in(0,1):
    assert x and min((q-f.a).dot(f.out)for q in p.v)>-.00061;hitwall+=1
   elif o.name==GROUND and i==0:
    assert x and abs(min(q.z for q in p.v)-BASE)<.0001;hitground+=1
   else:assert not x,(name,o.name,len(x));collisions+=1
 assert hitwall==2 and hitground==1
 old=old_east_check(scene)
 return {'new_meshes':4,'stair_risers':STEPS,'tread_run_m':round(SFOOT-SUPPER,3),'platform_length_m':round(SUPPER-LAND,3),'landing_height':TOP,'visible_outer_posts':len(locs),'old_wall_ground_rays':n,'new_scene_stair_and_air_rays':actual,'old_physical_bvh_clear':collisions,'wall_contact_pairs':hitwall,'ground_contact_pairs':hitground,'reference_overlay_pairs':ignored,'old_east_parts':len(old.objects)}
