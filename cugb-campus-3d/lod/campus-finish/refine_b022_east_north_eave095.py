"""B022 eastern north-wing ledge and visible silver rooftop duct silhouette."""
import bpy,bmesh,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
GROUP='B022东侧北翼 · 实见连续灰檐与银灰风管'
TAG='B022 east north eave 095'
A=Vector((32.093,245.822,0));B=Vector((30.736,279.364,0));U=(B-A).normalized();N=Vector((U.y,-U.x,0));Z=Vector((0,0,1))
START,END=25.45,33.52
OUTER=1.27;BOTTOM=3.66;TOP=3.94
SRC='官方095/l近照、094/f独立馆棚位置与灰檐背景，2025/2026同位航片东北檐亮块；局部保守拟合非测绘，未见端部与设备内部不作推断'
MATS={'连续灰檐':((.35,.37,.36),.68),'深灰外包边':((.20,.22,.22),.64),'银灰矩形外壳':((.63,.66,.63),.52),'银灰圆顶外壳':((.66,.68,.65),.45),'外壳窄分缝':((.29,.32,.30),.57)}
def pt(s,d,z):return A+U*s+N*d+Z*z
def root(scene):
 r,=[o for o in scene.objects if o.get('档案编号')=='B022' and o.get('地图ID')=='w299166891']
 pts=[r.matrix_world@v.co for v in r.data.vertices]
 assert all(min((q.xy-p.xy).length for q in pts)<.065 for p in (A,B))
 return r
def mat(k):
 name='B022东檐 · '+k;m=bpy.data.materials.get(name)
 if m:return m
 rgb,rough=MATS[k];m=bpy.data.materials.new(name);m.diffuse_color=(*rgb,1);m.use_nodes=True
 n=m.node_tree.nodes.get('Principled BSDF');n.inputs['Base Color'].default_value=(*rgb,1);n.inputs['Roughness'].default_value=rough
 return m
class Parts:
 def __init__(self):self.p={}
 def prism(self,k,profile,d0,d1):
  assert d0<d1
  v,f=self.p.setdefault(k,([],[]));n=len(v);L=len(profile)
  v.extend(pt(s,d,z) for d in (d0,d1) for s,z in profile)
  f.extend([tuple(n+i for i in range(L)),tuple(n+L+i for i in reversed(range(L)))])
  f.extend(tuple(n+x for x in (i,(i+1)%L,(i+1)%L+L,i+L))for i in range(L))
 def box(self,k,s0,s1,d0,d1,z0,z1):
  assert s0<s1 and z0<z1
  self.prism(k,[(s0,z0),(s1,z0),(s1,z1),(s0,z1)],d0,d1)
 def emit(self,col,r):
  for k,(v,f) in self.p.items():
   name='B022东檐 · '+k;m=bpy.data.meshes.new(name);m.from_pydata(v,[],f);m.update();bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(m);bm.free();m.update()
   o=bpy.data.objects.new(name,m);col.objects.link(o);m.materials.append(mat(k));o.parent=r;o.matrix_parent_inverse=r.matrix_world.inverted();o[TAG]=True;o['依据']=SRC
def apply(scene):
 r=root(scene);assert not scene.collection.children.get(GROUP)
 col=bpy.data.collections.new(GROUP);scene.collection.children.link(col);col['依据']=SRC;col['范围']='东墙北翼25.45–33.52m，仅可见灰檐与明辨的银灰外壳，不推断封闭间、管路内部或设备型号。'
 p=Parts();p.box('连续灰檐',START,END,-.045,OUTER-.055,BOTTOM,TOP);p.box('深灰外包边',START,END,OUTER-.055,OUTER,BOTTOM,TOP)
 # The close panorama shows a broad low duct, two upright rectangular
 # surfaces and a distinctive round-top external housing. Only visible
 # outlines are represented; no duct internals or hidden machinery.
 for s0,s1,z1 in ((27.8,29.25,4.64),(29.25,30.45,4.72),(31.25,32.55,4.38)):
  p.box('银灰矩形外壳',s0,s1,.30,1.035,TOP,z1)
 for s,z1 in ((28.51,4.64),(29.75,4.72),(31.91,4.38)):
  p.box('外壳窄分缝',s-.013,s+.013,1.035,1.049,TOP+.065,z1-.035)
 # Rounded vertical silhouette is deliberately a closed extruded profile,
 # not an assertion that a particular duct cross-section or vent is known.
 c=30.845;rad=.36;spring=4.84;prof=[(c-rad,TOP),(c+rad,TOP),(c+rad,spring)]
 prof.extend((c+rad*math.cos(i*math.pi/16),spring+rad*math.sin(i*math.pi/16)) for i in range(1,17))
 p.prism('银灰圆顶外壳',prof,.28,1.055)
 p.emit(col,r);bpy.context.view_layer.update();return check(scene)
def bv(o):return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(f.vertices)for f in o.data.polygons])
def check(scene):
 r=root(scene);col=scene.collection.children.get(GROUP);assert col and len(col.objects)==5
 obs={o.name.split(' · ')[-1]:o for o in col.objects};assert set(obs)==set(MATS)
 for o in obs.values():
  assert o.parent==r and o.get(TAG) and not o.hide_render and not o.hide_viewport
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0,o.name;bm.free()
  for v in o.data.vertices:
   q=o.matrix_world@v.co-A;assert START-.001<=q.dot(U)<=END+.001 and -.046<=q.dot(N)<=OUTER+.001,o.name
 e=bv(obs['连续灰檐']);t=bv(obs['深灰外包边']);rect=bv(obs['银灰矩形外壳']);roundtop=bv(obs['银灰圆顶外壳']);n=0
 for i in range(41):
  s=START+.07+(END-START-.14)*i/40
  for d in (.08,.23,.40,.62,.90,1.13):
   a,*_=e.ray_cast(pt(s,d,TOP+.03),-Z,.5);b,*_=e.ray_cast(pt(s,d,BOTTOM-.03),Z,.5)
   assert a and b and abs(a.z-TOP)<.001 and abs(b.z-BOTTOM)<.001;n+=2
  q,*_=t.ray_cast(pt(s,OUTER+.06,(TOP+BOTTOM)/2),-N,.2);assert q and abs((q-A).dot(N)-OUTER)<.001;n+=1
 for s,z in ((28.05,4.64),(28.82,4.64),(29.51,4.72),(30.2,4.72),(31.51,4.38),(32.31,4.38)):
  for d in (.39,.63,.92):
   q,*_=rect.ray_cast(pt(s,d,5.4),-Z,1.5);assert q and abs(q.z-z)<.001;n+=1
 for ds in (-.22,-.10,0,.10,.22):
  h=4.84+math.sqrt(.36**2-ds**2)
  q,*_=roundtop.ray_cast(pt(30.845+ds,.64,5.5),-Z,.8);assert q and abs(q.z-h)<.005;n+=1
 # Assembled physical positions are inspected independently of mesh BVH.
 bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();physical=0
 for i in range(21):
  s=START+.21+(END-START-.42)*i/20
  ok,hit,_,_,o,_=scene.ray_cast(dg,pt(s,OUTER+.09,BOTTOM+.12),-N,distance=.16)
  assert ok and o==obs['深灰外包边'],(s,o.name if o else None);physical+=1
 for s,z,k in ((28.2,4.64,'银灰矩形外壳'),(29.9,4.72,'银灰矩形外壳'),(30.845,5.20,'银灰圆顶外壳'),(32.0,4.38,'银灰矩形外壳')):
  ok,hit,_,_,o,_=scene.ray_cast(dg,pt(s,.71,z+.10),-Z,distance=.18)
  assert ok and o==obs[k],(s,o.name if o else None);physical+=1
 return {'editable_meshes':5,'nominal_eave_length_m':round(END-START,2),'nominal_eave_projection_m':OUTER,'actual_mesh_rays':n,'actual_scene_rays':physical,'original_hip_and_library_unchanged':True}
