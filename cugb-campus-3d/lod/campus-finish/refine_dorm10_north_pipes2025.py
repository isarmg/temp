"""Three directly seen pale rainpipe runs on B015 north central facade."""
import bpy,bmesh,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_dorm10_north_stonebelt2025 import A,U,N,Z,L,pt,local,bounds,COLS,check as old_belt_check
GROUP='B015 · 学10北长墙2025-26 · 三段实见竖管'
TAG='学10北墙三段实见竖管'
P1='https://www.cugb.edu.cn/u/cms/www/202509/26173902n5p7.jpg'
P2='https://www.cugb.edu.cn/u/cms/www/202603/24085746ns2n.jpg'
SOURCE=P1+' ; '+P2
EAVE='北面薄挑屋檐'
SPECS=((56.4067,5.8),(39.9209,7.2),(26.7323,10.0))
RAD=.0445;D=.425;TOP=15.10
NAMES=tuple('学10北墙实见竖管 · '+k for k in('三条浅色竖管及弯头','墙面短抱箍与檐下接头'))
MAT='学10北长墙 · 浅灰竖管'
def tree(o,dg=None):
 e=o.evaluated_get(dg)if dg else o
 return BVHTree.FromPolygons([e.matrix_world@v.co for v in e.data.vertices],[tuple(p.vertices)for p in e.data.polygons],all_triangles=False)
def axes(scene):
 col=scene.objects[COLS]
 avail=[q for q in bounds(col)if -.3<q[0] and q[1]<L+.2 and .035<q[2]<.038 and .334<q[3]<.338 and q[4]<2 and q[5]>15]
 assert len(avail)==21
 out=[]
 for intended,low in SPECS:
  q=min(avail,key=lambda q:abs((q[0]+q[1])/2-intended))
  s=(q[0]+q[1])/2;assert abs(s-intended)<.0003 and abs(q[1]-q[0]-.27)<.001
  out.append((s,low))
 return out
def pre(scene):
 dg=bpy.context.evaluated_depsgraph_get();ct=tree(scene.objects[COLS],dg);et=tree(scene.objects[EAVE],dg);n=0
 for s,low in axes(scene):
  for j in range(6):
   z=low+.15+(14.72-low-.15)*j/5
   for dx in(-.025,0,.025):
    q=ct.ray_cast(pt(s+dx,.8,z),-N,.7)[0];assert q is not None and abs(local(q)[1]-.336)<.0002;n+=1
  for dx in(-.02,0,.02):
   q=et.ray_cast(pt(s+dx,.8,15.10),-N,.7)[0];assert q is not None and abs(local(q)[1]-.345)<.0002;n+=1
 return n
class Mesh:
 def __init__(self):self.v=[];self.f=[]
 def add(self,v,f):
  k=len(self.v);self.v.extend(v);self.f.extend(tuple(k+i for i in q)for q in f)
 def box(self,s0,s1,d0,d1,z0,z1):
  v=[pt(s,d,z)for z in(z0,z1)for s,d in((s0,d0),(s1,d0),(s1,d1),(s0,d1))]
  self.add(v,[(0,1,2,3),(7,6,5,4),(4,5,1,0),(5,6,2,1),(6,7,3,2),(7,4,0,3)])
 def tube(self,s,r,rings):
  n=16;m=len(rings);v=[pt(s+r*math.cos(i*math.tau/n),d+r*math.sin(i*math.tau/n),z)for z,d in rings for i in range(n)]
  fs=[tuple(reversed(range(n))),tuple((m-1)*n+i for i in range(n))]
  for k in range(m-1):fs.extend((k*n+i,k*n+(i+1)%n,(k+1)*n+(i+1)%n,(k+1)*n+i)for i in range(n))
  self.add(v,fs)
 def emit(self,c,name,m):
  me=bpy.data.meshes.new(name);me.from_pydata(self.v,[],self.f);me.update()
  bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
  o=bpy.data.objects.new(name,me);c.objects.link(o);me.materials.append(m);o[TAG]=True;o['依据']=SOURCE
  return o
def geometry(scene):
 pipe,anchors=Mesh(),Mesh();rows=[]
 for s,low in axes(scene):
  # Only the visible run; do not fabricate concealed outlet or below-grade continuation.
  pipe.tube(s,RAD,[(low,D),(14.70,D),(14.80,D),(14.94,.409),(15.04,.391),(TOP,.391)])
  # The small upper socket meets the actual existing eave face at d=.3445,
  # 0.5mm penetration; the tube itself never cuts an old eave or frame.
  anchors.tube(s,.0465,[(15.055,.391),(15.135,.391)])
  anchors_z=tuple(low+.46+(14.35-low-.46)*i/(max(2,round((14.35-low)/2.6))-1)for i in range(max(2,round((14.35-low)/2.6))))
  for z in anchors_z:
   # Simple attachment pad at original column; no unverified screw microgeometry.
   anchors.box(s-.032,s+.032,.3355,.385,z-.018,z+.018)
  rows.append((s,low,anchors_z))
 return (pipe,anchors),rows
def material():
 m=bpy.data.materials.get(MAT)
 if m:return m
 m=bpy.data.materials.new(MAT);m.diffuse_color=(.73,.73,.68,1);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=m.diffuse_color;p.inputs['Roughness'].default_value=.72
 return m
def apply(scene):
 assert not bpy.data.collections.get(GROUP);pre(scene)
 c=bpy.data.collections.new(GROUP);scene.collection.children.link(c);c['依据']=SOURCE;c['范围']='北长墙前三处两期同位实见浅竖管，按原柱近似对位，保留明确可见上下界，不建第四处位置不稳或树遮地下接口。'
 parts,rows=geometry(scene);m=material()
 for p,name in zip(parts,NAMES):p.emit(c,name,m)
 bpy.context.view_layer.update();return check(scene)
def check(scene):
 n=pre(scene);c=bpy.data.collections[GROUP];assert {o.name for o in c.objects}==set(NAMES);dg=bpy.context.evaluated_depsgraph_get()
 parts,rows=geometry(scene);trees=[]
 for p,name in zip(parts,NAMES):
  o=scene.objects[name];assert o.get(TAG) and o.visible_get() and len(o.data.vertices)==len(p.v)
  assert all((o.matrix_world@v.co-q).length<.00011 for v,q in zip(o.data.vertices,p.v))
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges)and bm.calc_volume(signed=True)>0;bm.free();trees.append(tree(o,dg))
 rays=0
 for s,low,zs in rows:
  for i in range(9):
   z=low+.11+(14.58-low-.11)*i/8
   p=trees[0].ray_cast(pt(s,.8,z),-N,.7)[0];assert p is not None and abs(local(p)[1]-(D+RAD))<.0003
   ok,q,_,_,o,_=scene.ray_cast(dg,pt(s,.8,z),-N,distance=.7)
   assert ok and o.name==NAMES[0] and abs(local(q)[1]-(D+RAD))<.0003,(s,z,o.name if ok else None);rays+=2
  for z,d in((14.78,D),(14.94,.409),(15.04,.391)):
   p=trees[0].ray_cast(pt(s,.8,z),-N,.7)[0];assert p is not None and abs(local(p)[1]-(d+RAD))<.001;rays+=1
  # True socket contact and actual column-to-pipe connection.
  p=trees[1].ray_cast(pt(s,.8,15.09),-N,.7)[0];assert p is not None and abs(local(p)[1]-(.391+.0465))<.0003;rays+=1
  for z in zs:
   a=trees[1].ray_cast(pt(s,.338,z),N,.1)[0];assert a is not None and abs(local(a)[1]-.385)<.0003
   p=trees[0].ray_cast(pt(s,.350,z),N,.2)[0];assert p is not None and abs(local(p)[1]-(D-RAD))<.0003;rays+=2
  for dx in(-.08,.08):
   for z in(low+.30,12.77,14.15):
    assert all(t.ray_cast(pt(s+dx,.8,z),-N,.7)[0]is None for t in trees);rays+=2
  assert all(t.ray_cast(pt(s,.8,low-.13),-N,.7)[0]is None for t in trees);rays+=2
 contacts=collisions=0
 for o in scene.objects:
  if o.type!='MESH' or o.get(TAG) or o.hide_render or o.hide_viewport:continue
  bb=[o.matrix_world@Vector(q)for q in o.bound_box]
  for i,p in enumerate(parts):
   if any(max(q[k]for q in bb)<min(q[k]for q in p.v)or min(q[k]for q in bb)>max(q[k]for q in p.v)for k in range(3)):continue
   overlap=trees[i].overlap(tree(o,dg))
   if i==1 and o.name in(COLS,EAVE):
    assert overlap and min(local(q)[1]for q in p.v)>.3354;contacts+=1
   else:assert not overlap,(NAMES[i],o.name,len(overlap));collisions+=1
 assert contacts==2
 old=old_belt_check(scene)
 return {'new_meshes':2,'visible_pipe_runs':3,'visible_total_length_m':round(sum(TOP-low for s,low,z in rows),3),'old_column_eave_support_rays':n,'new_actual_and_exclusion_rays':rays,'old_physical_bvh_zero':collisions,'specified_support_contact_pairs':contacts,'old_belt':old}
