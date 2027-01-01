"""B065 roof envelope correction from two actual imagery views and prior facades.
Retain both original 9m archive mass and actual previously built 11.338m upper shell.
Add only visible stable rim segment and two roof forms on its real roof.
Not surveyed. No interiors, rooftop equipment function, or unknown south facade.
"""
import bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
COL='B065 · 校史馆屋面实见边缘及凸体'
ROOT='B065 · 中国地质大学校史馆 · w980542746'
NW=Vector((140.322,195.684));NE=Vector((160.552,196.29));SW=Vector((141.053,159.427))
U=(NE-NW).normalized();V=(SW-NW).normalized()
A=(.15,20.05,.16,30.5)
Z0,Z1=9.04,11.338
UPPER="史馆 · 素面体块补高（不推断背立面）"
RIM=.20;RH=.15
LONG=(16.35,18.65,4.8,16.0)
SQUARE=(16.6,19.55,18.2,21.25)
EDGE='校史馆屋面 · 连续浅灰边缘'
BLOCK1='校史馆屋面 · 东侧长形凸体'
BLOCK2='校史馆屋面 · 东侧中部方形凸体'
def pt(u,v,z):
 q=NW+U*u+V*v;return Vector((q.x,q.y,z))
def bvh(o):
 return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(p.vertices)for p in o.data.polygons],all_triangles=False)
def ray(t,u,v):
 return t.ray_cast(pt(u,v,25),Vector((0,0,-1)),25)[0]
def root(s):
 o=s.objects.get(ROOT);assert o and o.get('档案编号')=='B065' and len(o.data.vertices)==8
 return bvh(o)
def upper(s):
 o=s.objects.get(UPPER);assert o and not o.hide_render and len(o.data.vertices)==8
 return bvh(o)
def material(name,c):
 m=bpy.data.materials.get(name) or bpy.data.materials.new(name);m.diffuse_color=(*c,1);m.use_nodes=True
 q=m.node_tree.nodes.get('Principled BSDF');q.inputs['Base Color'].default_value=(*c,1);q.inputs['Roughness'].default_value=.79
 return m
def make(c,name,verts,faces,color):
 m=bpy.data.meshes.new(name);m.from_pydata(verts,[],faces);m.update();m.materials.append(material(name+' · 名义浅灰',color))
 bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0;bm.to_mesh(m);bm.free()
 o=bpy.data.objects.new(name,m);c.objects.link(o)
 o['依据']='实际两期Wayback屋面轮廓与原已建西/东立面位；名义估配，非测绘。'
 return o
def xyrect(a):
 u0,u1,v0,v1=a;return ((u0,v0),(u1,v0),(u1,v1),(u0,v1))
def rect(c,name,a,z0,z1,color):
 poly=xyrect(a);v=[pt(u,w,z)for z in (z0,z1)for u,w in poly]
 f=((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7));return make(c,name,v,f,color)
def edge(c):
 a,b,d,e=A;poly=xyrect(A);inner=xyrect((a+RIM,b-RIM,d+RIM,e-RIM));verts=[pt(u,v,z)for z in (Z1,Z1+RH)for ring in (poly,inner)for u,v in ring];f=[]
 for i in range(4):
  j=(i+1)%4;f.extend(((i,j,4+j,4+i),(8+i,12+i,12+j,8+j),(i,8+i,8+j,j),(4+i,4+j,12+j,12+i)))
 return make(c,EDGE,verts,f,(.58,.59,.56))
def apply(s):
 assert COL not in bpy.data.collections;r=root(s);top=upper(s)
 c=bpy.data.collections.new(COL);s.collection.children.link(c)
 c['说明']='原9m档案及既有11.338m补高实体完整保留；仅在原屋面建立可辨北部边缘与两凸体。未证南侧区域不改，不推真实设备用途。'
 for u in (A[0],A[1]):
  for v in (A[2],A[3]):
   q=ray(r,u,v);assert q and abs(q.z-9.04)<.002
   q=ray(top,u,v);assert q and abs(q.z-Z1)<.002
 edge(c)
 rect(c,BLOCK1,LONG,Z1,Z1+.44,(.39,.41,.39))
 rect(c,BLOCK2,SQUARE,Z1,Z1+.38,(.55,.56,.53))
 bpy.context.view_layer.update()
 return check(s)
def inside(a,u,v):return a[0]<u<a[1] and a[2]<v<a[3]
def live(s,d,u,v):
 ok,p,no,idx,obj,_=s.ray_cast(d,pt(u,v,25),Vector((0,0,-1)),distance=25)
 if ok and obj.name=='B065 · 屋顶编号':
  low=min((obj.matrix_world@Vector(v)).z for v in obj.bound_box)-.003
  # Roof annotation can be below the new surface; only skip if it was the first hit.
  ok,p,no,idx,obj,_=s.ray_cast(d,pt(u,v,low),Vector((0,0,-1)),distance=low)
 return ok,p,obj
def check(s):
 c=bpy.data.collections[COL];assert len(c.objects)==3
 r=root(s);top=upper(s);t={o.name:bvh(o)for o in c.objects};d=bpy.context.evaluated_depsgraph_get()
 for o in c.objects:
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0;bm.free()
 probes=0;sceneprobes=0;outer=0
 a,b,f,g=A
 for i in range(21):
  u=a+(b-a)*(i+.5)/21
  for j in range(31):
   v=f+(g-f)*(j+.5)/31
   q=ray(r,u,v);hit=ray(top,u,v)
   assert q and hit and abs(q.z-9.04)<.002 and abs(hit.z-Z1)<.003
   if inside(LONG,u,v):assert abs(ray(t[BLOCK1],u,v).z-Z1-.44)<.003
   if inside(SQUARE,u,v):assert abs(ray(t[BLOCK2],u,v).z-Z1-.38)<.003
   probes+=1
   if i in (2,6,10,14,18)and j in (2,8,14,20,27):
    ok,hit,obj=live(s,d,u,v)
    exp=BLOCK1 if inside(LONG,u,v)else BLOCK2 if inside(SQUARE,u,v)else UPPER
    assert ok and obj.name==exp,(u,v,obj.name if obj else None,exp)
    sceneprobes+=1
 for u in (2,5,8,11,14,17):
  for v in (32,34):
   ok,p,obj=live(s,d,u,v);assert ok and obj.name==UPPER and abs(p.z-Z1)<.003,(u,v,obj.name if obj else None)
   outer+=1
 for u,v in ((a+RIM/2,10),(b-RIM/2,10),(10,f+RIM/2),(10,g-RIM/2)):
  ok,p,obj=live(s,d,u,v);assert ok and obj.name==EDGE and abs(p.z-Z1-RH)<.003,(u,v,obj.name if obj else None)
  sceneprobes+=1
 res={'editable_meshes':3,'original_mass_and_roof_support_probes':probes,'actual_scene_probes':sceneprobes,'retained_south_lower_roof_probes':outer,'nominal_main_roof_m':Z1}
 print('B065 roof transition',res,flush=True);return res
