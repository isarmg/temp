"""B015 south-facing eastern wing: visible stone footing and lower beam/column return."""
import bpy,bmesh,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_dorm10_east113 import check as east_check
from refine_dorm9_se_lower2025 import satellite_overlay
GROUP='学10东南113 · 灰石楼脚及框梁返面';TAG='学10东南113南翼石脚'
NAMES=tuple('学10东南113 · '+k for k in('连续深灰石脚','石板横竖缝','浅灰压顶条','东角竖柱回面','首跨下柱及灰梁'))
A=Vector((33.645,135.823,0));B=Vector((1.698,134.916,0));U=(B-A).normalized();Z=Vector((0,0,1));N=Z.cross(U)
ROOT='B015 · 学10楼 · w244249226';SAT='S2B_50TMK_20260923_0_L2A'
SOURCE='https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820832/imgs/mobile_r.jpg'
CROSS='https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820834/imgs/mobile_b.jpg'
SIDE='https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820830/imgs/mobile_r.jpg'
S0,S1=.018,13.8;BASE=-.0005
def p(s,d,z):return A+U*s+N*d+Z*z
def local(q):
 q=q-A;return q.dot(U),q.dot(N),q.z
class Mesh:
 def __init__(self):self.v=[];self.f=[]
 def box(self,a,b,d0,d1,z0,z1):
  k=len(self.v);self.v.extend(p(s,d,z)for z in(z0,z1)for s,d in((a,d0),(b,d0),(b,d1),(a,d1)))
  self.f.extend(tuple(k+i for i in q)for q in((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)))
 def emit(self,c,name,m):
  me=bpy.data.meshes.new(name);me.from_pydata(self.v,[],self.f);me.update();bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free();o=bpy.data.objects.new(name,me);c.objects.link(o);o[TAG]=True;o['依据']=SOURCE+' ; '+CROSS+' ; '+SIDE;me.materials.append(m)
def geometry():
 foot,joints,cap,corner,beam=[Mesh()for _ in NAMES]
 foot.box(S0,S1,BASE,.138,.04,1.270)
 for z in(.52,1.02):joints.box(S0+.005,S1-.005,.1385,.141,z-.003,z+.003)
 for j in range(1,13):
  s=S0+(S1-S0)*j/13
  for lo,hi in((.06,.517),(.523,1.017),(1.023,1.266)):joints.box(s-.003,s+.003,.1385,.141,lo,hi)
 cap.box(S0,S1,.015,.169,1.274,1.335)
 # Visible corner light-gray pilaster return, linked to the original east
 # corner geometry but separated at the exact corner and original roof.
 corner.box(S0,.55,BASE,.249,1.339,14.10)
 # One clearly visible adjacent lower pilaster; no tree-hidden upper columns.
 beam.box(3.43,3.80,BASE,.239,1.339,3.556)
 beam.box(.554,S1,BASE,.266,3.560,3.900)
 return foot,joints,cap,corner,beam
def tree(o,dg):
 e=o.evaluated_get(dg);return BVHTree.FromPolygons([e.matrix_world@v.co for v in e.data.vertices],[tuple(p.vertices)for p in e.data.polygons])
def pre(scene):
 root=scene.objects[ROOT];assert root.get('档案编号')=='B015'and root.get('地图ID')=='w244249226'
 for q in(A,B):assert min((Vector((v.x,v.y,0))-q).length for v in (root.matrix_world@x.co for x in root.data.vertices))<.003
 dg=bpy.context.evaluated_depsgraph_get();w=tree(root,dg);n=0
 for s in(.12,.35,.7,1.8,3.6,5.0,7.8,10.5,13.6):
  for z in(.15,.65,1.1,1.55,3.5,3.73,6.0,10.0,14.0):
   q=w.ray_cast(p(s,.55,z),-N,.7)[0];assert q is not None and abs(local(q)[1])<.0002,(s,z,q);n+=1
 assert east_check(scene)['objects']==13
 return n
def apply(scene):
 assert not bpy.data.collections.get(GROUP);pre(scene);c=bpy.data.collections.new(GROUP);scene.collection.children.link(c);c['范围']='东短面转角向西约13.8m的南面低深灰石脚、可见首层框梁和两处灰柱返面，不加被树遮挡的窗门/外机及未知高段柱。'
 stone=scene.objects['B015 东端113 · 全宽石勒脚'].data.materials[0];gray=scene.objects['B015 东端113 · 框架与层梁'].data.materials[0]
 joint=bpy.data.materials.new('学10东南113 · 深石板缝');joint.diffuse_color=(.17,.19,.21,1);joint.use_nodes=True;joint.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=joint.diffuse_color
 for a,k,m in zip(geometry(),NAMES,(stone,joint,stone,gray,gray)):a.emit(c,k,m)
 bpy.context.view_layer.update();return check(scene)
def check(scene):
 n=pre(scene);c=bpy.data.collections[GROUP];assert {o.name for o in c.objects}==set(NAMES);dg=bpy.context.evaluated_depsgraph_get()
 parts=geometry();obs=[scene.objects[k]for k in NAMES];ts=[]
 for o,q in zip(obs,parts):
  assert o.get(TAG)and o.visible_get()and len(o.data.vertices)==len(q.v)
  assert all((o.matrix_world@v.co-w).length<.0001 for v,w in zip(o.data.vertices,q.v))
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges)and bm.calc_volume(signed=True)>0;bm.free();ts.append(tree(o,dg))
 r=0;clear=0
 for s in(.07,.32,.70,1.65,2.45,3.55,4.60,5.75,6.95,8.4,9.50,10.65,11.8,12.8,13.70):
  for z,i,d in((.24,0,.138),(.52,1,.141),(.8,0,.138),(1.02,1,.141),(1.30,2,.169)):
   h,q,_,_,o,_=scene.ray_cast(dg,p(s,.55,z),-N,distance=.8)
   assert h and o==obs[i]and abs(local(q)[1]-d)<.001,(s,z,o.name if h else None,q);r+=1
  for z in(3.65,3.80):
   k=3 if s<.55 else 4;d=.249 if k==3 else .266
   h,q,_,_,o,_=scene.ray_cast(dg,p(s,.55,z),-N,distance=.8);assert h and o==obs[k]and abs(local(q)[1]-d)<.001;r+=1
 for z in(1.6,3.5,5.0,8.0,11.5,14.0):
  h,q,_,_,o,_=scene.ray_cast(dg,p(.30,.6,z),-N,distance=.8);assert h and o==obs[3];r+=1
 for z in(1.5,2.2,3.4):
  h,q,_,_,o,_=scene.ray_cast(dg,p(3.6,.55,z),-N,distance=.8);assert h and o==obs[4];r+=1
 for s in(.8,2.7,4.3,7.6,10.5,13.5,14.10):
  for z in(2.0,3.1,4.4,7.0,11.0):
   h,q,_,_,o,_=scene.ray_cast(dg,p(s,.55,z),-N,distance=.8);assert h and o.name==ROOT and abs(local(q)[1])<.0002,(s,z,o.name if h else None);clear+=1
 zero=contacts=refs=0;bounds=[([min(q[k]for q in p.v)for k in range(3)],[max(q[k]for q in p.v)for k in range(3)])for p in parts]
 for o in scene.objects:
  if o in obs or o.type!='MESH'or o.hide_viewport or o.hide_render:continue
  bb=[o.matrix_world@Vector(q)for q in o.bound_box]
  for i,(lo,hi)in enumerate(bounds):
   if any(max(q[k]for q in bb)<lo[k]or min(q[k]for q in bb)>hi[k]for k in range(3)):continue
   if o.name==SAT:assert satellite_overlay(o);refs+=1;continue
   ov=ts[i].overlap(tree(o,dg))
   if o.name==ROOT and i in(0,3,4):
    assert ov and abs(min(local(q)[1]for q in parts[i].v)-BASE)<.0001;contacts+=1
   else:assert not ov,(NAMES[i],o.name,len(ov));zero+=1
 assert contacts==3
 return {'meshes':5,'visible_gray_foot_length_m':round(S1-S0,3),'corner_pilaster_height_m':round(14.1-1.339,3),'old_wall_support_rays':n,'new_physical_surface_rays':r,'unproven_wall_retained_rays':clear,'physical_zero':zero,'exact_wall_microcontacts':contacts,'reference_pairs':refs,'old_east_end':east_check(scene)}
