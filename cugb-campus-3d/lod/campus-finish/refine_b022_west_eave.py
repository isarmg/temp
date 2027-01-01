"""B022 staff cafeteria exterior west equipment eave; two dated aerials and street photo."""
import math,bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
COL='B022西侧 · 实见设备挑檐'
TAG='B022 west eave 2025/2026'
A=Vector((14.223,245.732,0)); B=Vector((12.410,278.811,0)); U=(B-A).normalized(); N=Vector((-U.y,U.x,0)); Z=Vector((0,0,1))
START,END=2.62,8.05
# Width from west wall, in metres: conservative visual fit to south low wing in both captures.
OUTER,INNER=1.62,.07
TOP=3.895; BOTTOM=3.635
# Relative positions along the west building axis, not direct absolute image coordinates.
UNITS=((4.15,.92,.74,.75),(6.02,.92,.72,.83))
MATS={
 '灰色连续挑檐':((.255,.277,.273),.66),
 '西檐深灰包边':((.16,.18,.18),.63),
 '设备浅灰外壳':((.68,.70,.68),.56),
 '设备深色外饰网':((.23,.25,.24),.69),
 '设备低托脚':((.32,.33,.32),.74),
}
SRC='校方099/6664819右面、西侧灰色挑檐及可见设备；2025-04-23与2026-01邻区独立航片上的南段设备檐和其南簇；中北亮块不作屋顶设备定位；视觉估配非测绘'
def pt(s,d,z):return A+s*U+d*N+z*Z
def root_for(scene):
 r,=[o for o in scene.objects if o.get('档案编号')=='B022' and o.get('地图ID')=='w299166891']
 v=[r.matrix_world@p.co for p in r.data.vertices]
 assert all(min((q.xy-p.xy).length for q in v)<.065 for p in (A,B))
 return r
def material(k):
 name='B022西檐 · '+k
 m=bpy.data.materials.get(name)
 if m:return m
 m=bpy.data.materials.new(name);rgb,rough=MATS[k];m.diffuse_color=(*rgb,1);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*rgb,1);p.inputs['Roughness'].default_value=rough
 return m
class Parts:
 def __init__(self):self.p={}
 def box(self,k,s0,s1,d0,d1,z0,z1):
  assert s0<s1 and d0<d1 and z0<z1
  v,f=self.p.setdefault(k,([],[])); n=len(v)
  v.extend(pt(s,d,z) for z in (z0,z1) for s,d in ((s0,d0),(s1,d0),(s1,d1),(s0,d1)))
  f.extend(tuple(n+j for j in face) for face in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)))
 def emit(self,c,r):
  for k,(v,f) in self.p.items():
   name='B022西檐 · '+k;me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);me.update()
   bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free();me.update()
   o=bpy.data.objects.new(name,me);c.objects.link(o);me.materials.append(material(k));o.parent=r;o.matrix_parent_inverse=r.matrix_world.inverted();o[TAG]=True
   o['依据']=SRC;o['档案关联']='B022/w299166891'
def apply(scene):
 r=root_for(scene);assert not scene.collection.children.get(COL)
 c=bpy.data.collections.new(COL);scene.collection.children.link(c);c['依据']=SRC
 c['范围']='西墙南端起2.62–8.05m，挑檐1.62m；不改整宽红瓦屋顶、墙、道路、其他设备。2壳仅南簇内保守模型量，非盘点。'
 p=Parts()
 # Continuous real solid, divided only at outer trim, not fake fragments.
 p.box('灰色连续挑檐',START,END,-INNER,OUTER-.035,BOTTOM,TOP)
 p.box('西檐深灰包边',START,END,OUTER-.035,OUTER,BOTTOM,TOP)
 for s,d,w,h in UNITS:
  # Visible pale exterior boxes on shallow feet; no wiring, functional internals or speculative services.
  d0,d1=d-w/2,d+w/2;s0,s1=s-.44,s+.44
  for sf in (s0+.075,s1-.075):p.box('设备低托脚',sf-.05,sf+.05,d0+.055,d1-.055,TOP,TOP+.065)
  p.box('设备浅灰外壳',s0,s1,d0,d1,TOP+.065,TOP+.065+h)
  for j in range(6):
   z=TOP+.16+j*(h-.18)/6
   p.box('设备深色外饰网',s0+.10,s1-.10,d1,d1+.018,z,z+.022)
 p.emit(c,r);bpy.context.view_layer.update();return c
def check(scene):
 r=root_for(scene);c=scene.collection.children.get(COL);assert c and len(c.objects)==len(MATS)
 obs={o.name.split(' · ')[-1]:o for o in c.objects};assert set(obs)==set(MATS)
 for o in obs.values():
  assert o.parent==r and o.get(TAG) and not o.hide_render and not o.hide_viewport
  bm=bmesh.new();bm.from_mesh(o.data)
  assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0,o.name;bm.free()
  for v in o.data.vertices:
   q=o.matrix_world@v.co-A
   assert START-.001<=q.dot(U)<=END+.001 and -INNER-.001<=q.dot(N)<=OUTER+.001,o.name
 def bv(o):return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(f.vertices) for f in o.data.polygons])
 eave=bv(obs['灰色连续挑檐']);shell=bv(obs['设备浅灰外壳']);trim=bv(obs['西檐深灰包边'])
 probes=0
 for i in range(41):
  s=START+.09+(END-START-.18)*i/40
  for d in (.12,.30,.55,.85,1.15,1.48):
   p,*_=eave.ray_cast(pt(s,d,TOP+.02),-Z,1.0);q,*_=eave.ray_cast(pt(s,d,BOTTOM-.02),Z,1.0)
   assert p is not None and q is not None and abs(p.z-TOP)<.001 and abs(q.z-BOTTOM)<.001
   probes+=2
  p,*_=trim.ray_cast(pt(s,OUTER+.05,(TOP+BOTTOM)/2),-N,.20);assert p is not None and abs((p-A).dot(N)-OUTER)<.001;probes+=1
 for s,d,w,h in UNITS:
  for ds in (-.27,0,.27):
   for dd in (-w/3,0,w/3):
    p,*_=shell.ray_cast(pt(s+ds,d+dd,TOP+1.20),-Z,1.35);assert p is not None and abs(p.z-(TOP+.065+h))<.001;probes+=1
  p,*_=eave.ray_cast(pt(s,d,TOP+.015),-Z,.05);assert p is not None and abs(p.z-TOP)<.001;probes+=1
 bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get(); scene_rays=0
 # Actual assembled scene checks at exposed edge and outer roof surface.
 for i in range(21):
  s=START+.2+(END-START-.4)*i/20
  p=pt(s,OUTER+.11,TOP-.09);hit,q,_,_,o,_=scene.ray_cast(dg,p,-N,distance=.18)
  assert hit and o==obs['西檐深灰包边'],(s,o.name if o else None);scene_rays+=1
 for s,d,w,h in UNITS:
  p=pt(s,d,TOP+.065+h+.12);hit,q,_,_,o,_=scene.ray_cast(dg,p,-Z,distance=.18)
  assert hit and o==obs['设备浅灰外壳'],(s,o.name if o else None);scene_rays+=1
 return {'editable_meshes':len(obs),'nominal_eave_length_m':round(END-START,2),'nominal_projection_m':OUTER,'equipment_shells':len(UNITS),'mesh_rays':probes,'actual_scene_rays':scene_rays,'prior_red_hip_untouched':True}
