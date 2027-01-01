"""B014 northeast north-face visible middle glazing; no inference past tree cover."""
import math,bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_dorm14_north import Facade,COL,PREFIX
from check_dorm14_north import verify as _old_verify
from refine_dorm9_se_lower2025 import satellite_overlay
def old_verify(scene,parts):
 o=scene.objects.get("S2B_50TMK_20260923_0_L2A")
 if not o:return _old_verify(scene,parts)
 assert satellite_overlay(o)
 old=o.hide_viewport
 try:
  o.hide_viewport=True;bpy.context.view_layer.update();return _old_verify(scene,parts)
 finally:
  o.hide_viewport=old;bpy.context.view_layer.update()
GROUP='B014 · 学14北面096 · 东北可辨中层窗'
TAG='学14北面096东北中层窗'
P1='https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820815/imgs/mobile_l.jpg'
P2='https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820816/imgs/mobile_r.jpg'
WALL=PREFIX+'北墙同色实面'
KEYS=('暗槽闭合背板','青灰窗玻璃','乳白铝分格','外挑灰窗台')
NAMES=tuple('学14北面中窗 · '+k for k in KEYS)
# Measured from the existing northeast endpoint inward; widths nominal,
# photo-visible section only, original 5-storey level heights retained.
ROWS=((.38,6.00,4.06,5.66,6),(4.18,5.94,6.97,8.57,2))
MATS=('门窗阴影凹槽','暗绿灰窗玻璃','浅灰乳白铝分格','浅灰乳白铝分格')
def tree(o,dg=None):
 e=o.evaluated_get(dg) if dg else o
 return BVHTree.FromPolygons([e.matrix_world@v.co for v in e.data.vertices],[tuple(p.vertices)for p in e.data.polygons],all_triangles=False)
def spans(f):return [(f.length-b,f.length-a,z0,z1,n)for a,b,z0,z1,n in ROWS]
def pre(scene):
 f=Facade(scene);old=bpy.data.collections[COL];assert len(old.objects)==23
 w=tree(scene.objects[WALL]);n=0
 for a,b,z0,z1,count in spans(f):
  for i in range(count):
   for s in(a+(i+.24)*(b-a)/count,a+(i+.72)*(b-a)/count):
    for z in(z0+.12,(z0+z1)/2,z1-.12):
     p=w.ray_cast(f.p(s,.4,z),-f.n,.5)[0]
     assert p is not None and abs(f.point(p)[1]-.017)<.0002;n+=1
 return f,n
class Mesh:
 def __init__(self):self.v=[];self.f=[]
 def add(self,f,a,b,d0,d1,z0,z1):
  assert a<b and d0<d1 and z0<z1
  i=len(self.v);self.v.extend(f.p(s,d,z)for z in(z0,z1)for s,d in((a,d0),(b,d0),(b,d1),(a,d1)))
  self.f.extend(tuple(i+k for k in q)for q in((0,1,2,3),(7,6,5,4),(4,5,1,0),(5,6,2,1),(6,7,3,2),(7,4,0,3)))
 def emit(self,c,name,mat):
  me=bpy.data.meshes.new(name);me.from_pydata(self.v,[],self.f);me.update()
  bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
  o=bpy.data.objects.new(name,me);c.objects.link(o);me.materials.append(mat);o[TAG]=True;o['依据']=P1+' ; '+P2
  return o
def geometry(f):
 back,glass,frame,sill=[Mesh()for _ in KEYS]
 for a,b,z0,z1,n in spans(f):
  back.add(f,a-.022,b+.022,.0165,.064,z0-.016,z1+.016)
  sill.add(f,a-.070,b+.070,.0165,.193,z0-.076,z0+.014)
  split=z0+.70*(z1-z0)
  for i in range(n):
   aa=a+(b-a)*i/n;bb=a+(b-a)*(i+1)/n
   for lo,hi in((z0+.030,split-.020),(split+.020,z1-.030)):
    glass.add(f,aa+.020,bb-.020,.062,.089,lo,hi)
  for p in range(n+1):
   s=a+(b-a)*p/n
   frame.add(f,s-.020,s+.020,.077,.124,z0,z1)
  for z in(z0+.019,split,z1-.018):
   frame.add(f,a-.022,b+.022,.077,.122,z-.018,z+.018)
 return back,glass,frame,sill
def apply(scene):
 assert not bpy.data.collections.get(GROUP);f,_=pre(scene)
 c=bpy.data.collections.new(GROUP);scene.collection.children.link(c)
 c['依据']=P1+' ; '+P2;c['范围']='北广场东北外角二层六格、三层仅两格清晰窗段；未确认其余中层不扩张，尺寸按原楼层和实景投影估配非测绘。'
 for m,name,mat in zip(geometry(f),NAMES,MATS):m.emit(c,name,bpy.data.materials[mat])
 bpy.context.view_layer.update();return check(scene)
def check(scene):
 f,oldrays=pre(scene);c=bpy.data.collections[GROUP];assert {o.name for o in c.objects}==set(NAMES);dg=bpy.context.evaluated_depsgraph_get()
 parts=geometry(f);trees=[]
 for name,p in zip(NAMES,parts):
  o=scene.objects[name];assert o.get(TAG) and o.visible_get() and len(o.data.vertices)==len(p.v)
  assert all((o.matrix_world@v.co-q).length<.00012 for v,q in zip(o.data.vertices,p.v))
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges)and bm.calc_volume(signed=True)>0;bm.free();trees.append(tree(o,dg))
 n=0
 def actual(s,z,idx,d):
  ok,p,_,_,o,_=scene.ray_cast(dg,f.p(s,.35,z),-f.n,distance=.45)
  assert ok and o.name==NAMES[idx] and abs(f.point(p)[1]-d)<.0005,(s,z,o.name if o else None,f.point(p)if ok else None)
 for a,b,z0,z1,count in spans(f):
  for i in range(count):
   l=a+(b-a)*i/count;r=a+(b-a)*(i+1)/count
   for s in(l+.29*(r-l),l+.67*(r-l)):
    for z in(z0+.33*(z1-z0),z0+.83*(z1-z0)):
     actual(s,z,1,.089);n+=1
   actual(l,z0+.4*(z1-z0),2,.124);actual((l+r)/2,z0+.70*(z1-z0),2,.122);actual((l+r)/2,z0-.04,3,.193);n+=3
  for s in(a-.18,b+.18):
   assert all(t.ray_cast(f.p(s,.4,(z0+z1)/2),-f.n,.5)[0]is None for t in trees)
   n+=4
 # No new overlap with original physical meshes except 0.5mm explicit old wall support.
 bounds=[(name,[scene.objects[name].matrix_world@Vector(q)for q in scene.objects[name].bound_box])for name in NAMES]
 hits=tests=0
 for o in scene.objects:
  if o.type!='MESH' or o.get(TAG) or o.hide_render or o.hide_viewport:continue
  ob=[o.matrix_world@Vector(q)for q in o.bound_box]
  for i,(name,bb)in enumerate(bounds):
   if any(max(p[k]for p in ob)<min(p[k]for p in bb)or min(p[k]for p in ob)>max(p[k]for p in bb)for k in range(3)):continue
   overlap=trees[i].overlap(tree(o,dg))
   if o.name==WALL and i in(0,3):
    assert overlap and min(f.point(p)[1]for p in parts[i].v)>.0164;hits+=1
   else:assert not overlap,(name,o.name,len(overlap));tests+=1
 assert hits==2
 # Independent nonparent means legacy old geometry stays strictly unchanged.
 old=old_verify(scene,bpy.data.collections[COL])
 return {'new_meshes':4,'visible_pane_columns':8,'visible_rows':2,'old_wall_support':oldrays,'new_scene_and_exclusion_rays':n,'physical_collision_tests':tests,'validated_wall_microcontacts':hits,'legacy_north':old}
