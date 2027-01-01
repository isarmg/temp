"""B028: observed southbound continuation of grey pedestrian pavement from display corner."""
import bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_yaolan_sw_display import Parts,parallel,WALK,MATERIALS
from refine_dorm9_se_lower2025 import satellite_overlay
GROUP='学16东北087 · 屏前灰砖南向连续步道';TAG='学16东北087南向灰砖'
NAMES=('学16东北087 · 连续灰砖接续','学16东北087 · 外侧淡石缘')
GROUND='OSM 校园地表';SAT='S2B_50TMK_20260923_0_L2A';ROOT='B028 · 学16楼 · w361378723'
SRC='https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/'
SOURCE=SRC+'63820806/imgs/mobile_l.jpg；'+SRC+'63820805/imgs/mobile_b.jpg；'+SRC+'63820804/imgs/mobile_l.jpg'
def xy(x,y):return Vector((x,y,0.))
U=xy(.5740287575251842,-.8188351394109153)
# Independent existing walk end; 6mm open construction seam, no modification.
A=parallel(.14)[-1]+U*.006;B=parallel(1.43)[-1]+U*.006
INNER=[A,xy(115.48,107.76),xy(116.40,106.70),xy(116.936,105.31),xy(116.936,102.50)]
OUTER=[B,xy(117.05,108.54),xy(118.55,107.05),xy(119.22,105.31),xy(119.22,102.50)]
# Outer stone edge is physical continuation only of visible pedestrian-side rim.
RIM=[xy(p.x+.004,p.y)for p in OUTER[1:]];RIMOUT=[xy(p.x+.146,p.y)for p in OUTER[1:]]
POLYS=(INNER+list(reversed(OUTER)),RIM+list(reversed(RIMOUT)))
BOTTOM=-.0205;TOPS=(.05,.081)
def geometry():
 out=[]
 for poly,top in zip(POLYS,TOPS):
  g=Parts();g.slab(poly,BOTTOM,top);out.append(g)
 return out
def tree(o,dg):
 e=o.evaluated_get(dg);return BVHTree.FromPolygons([e.matrix_world@v.co for v in e.data.vertices],[tuple(p.vertices)for p in e.data.polygons])
def inpoly(p,poly):
 return sum((a.y>p.y)!=(b.y>p.y) and p.x<(b.x-a.x)*(p.y-a.y)/(b.y-a.y)+a.x for a,b in zip(poly,poly[1:]+poly[:1]))%2==1
def pre(scene):
 root=scene.objects[ROOT];assert root.get('档案编号')=='B028' and root.get('地图ID')=='w361378723'
 old=scene.objects[WALK];vs=[old.matrix_world@v.co for v in old.data.vertices]
 for p in (parallel(.14)[-1],parallel(1.43)[-1]):assert min((q-Vector((p.x,p.y,.05))).length for q in vs)<.0001
 g=tree(scene.objects[GROUND],bpy.context.evaluated_depsgraph_get());cnt=0
 for i in range(35):
  for j in range(69):
   p=xy(114.8+i*.136,102.55+j*.10)
   if not inpoly(p,POLYS[0]):continue
   h=g.ray_cast(p+Vector((0,0,.3)),Vector((0,0,-1)),.4)[0];assert h is not None and abs(h.z+.02)<.0001;cnt+=1
 return cnt
def apply(scene):
 assert not bpy.data.collections.get(GROUP);pre(scene);c=bpy.data.collections.new(GROUP);scene.collection.children.link(c);c['依据']=SOURCE;c['范围']='旧屏前灰砖南续约7m，仅照片能辨近端行人带，不以停车或未知道路宽度作铺装边界。'
 for g,name,key in zip(geometry(),NAMES,('walk','curb')):
  o=g.emit(c,name,key);o[TAG]=True;o['依据']=SOURCE
 bpy.context.view_layer.update();return check(scene)
def check(scene):
 base=pre(scene);c=bpy.data.collections[GROUP];assert {o.name for o in c.objects}==set(NAMES);dg=bpy.context.evaluated_depsgraph_get();obs=[scene.objects[n]for n in NAMES];gs=geometry();ts=[];zero=contacts=refs=0
 for o,g in zip(obs,gs):
  assert o.get(TAG) and o.visible_get() and len(o.data.vertices)==len(g.v)
  assert all((o.matrix_world@a.co-Vector(b)).length<.0001 for a,b in zip(o.data.vertices,g.v))
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges)and bm.calc_volume(signed=True)>0;bm.free();ts.append(tree(o,dg))
 r=0
 for i in range(38):
  for j in range(69):
   p=xy(114.88+i*.12,102.55+j*.10)
   if not inpoly(p,POLYS[0]):continue
   h,q,_,_,o,_=scene.ray_cast(dg,p+Vector((0,0,.22)),Vector((0,0,-1)),distance=.3);assert h and o==obs[0] and abs(q.z-TOPS[0])<.0001,(p,o.name if h else None);r+=1
 for a,b in zip(RIM,RIM[1:]):
  for f in (.1,.3,.5,.7,.9):
   p=a.lerp(b,f)+xy(.070,0);h,q,_,_,o,_=scene.ray_cast(dg,p+Vector((0,0,.22)),Vector((0,0,-1)),distance=.3);assert h and o==obs[1] and abs(q.z-TOPS[1])<.0001,(p,o.name if h else None);r+=1
 # old walk center remains; new stop at south and outside free of new objects.
 control=0
 for p in [xy(112,111.5),xy(115.2,109.45),xy(117.4,102.42),xy(119.5,104.0),xy(116.8,104.0),xy(115.2,107.0)]:
  h,q,_,_,o,_=scene.ray_cast(dg,p+Vector((0,0,.25)),Vector((0,0,-1)),distance=.35);assert not h or o not in obs,(p,o.name if h else None);control+=1
 for o in scene.objects:
  if o in obs or o.type!='MESH'or o.hide_viewport or o.hide_render:continue
  bb=[o.matrix_world@Vector(q)for q in o.bound_box]
  for i,g in enumerate(gs):
   lo=[min(q[k]for q in g.v)for k in range(3)];hi=[max(q[k]for q in g.v)for k in range(3)]
   if any(max(q[k]for q in bb)<lo[k]or min(q[k]for q in bb)>hi[k]for k in range(3)):continue
   if o.name==SAT:assert satellite_overlay(o);refs+=1;continue
   ov=ts[i].overlap(tree(o,dg))
   if o.name==GROUND:assert ov and abs(lo[2]-BOTTOM)<.0001;contacts+=1
   else:assert not ov,(NAMES[i],o.name,len(ov));zero+=1
 assert contacts==2 and not ts[0].overlap(ts[1])
 def area(poly):return abs(sum(a.x*b.y-b.x*a.y for a,b in zip(poly,poly[1:]+poly[:1]))/2)
 return {'meshes':2,'estimated_path_area_m2':round(area(POLYS[0]),3),'visible_path_length_m':round(sum((b-a).length for a,b in zip(INNER,INNER[1:])),3),'native_ground_rays':base,'physical_surface_rays':r,'outside_control_rays':control,'ordinary_collision_clear':zero,'exact_ground_contacts':contacts,'reference_pairs':refs}
