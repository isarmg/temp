"""B020 roof: only the interior persistent white paired rooftop forms.
Two independently viewed Wayback versions agree on two short rows.
Do not infer equipment type or model ambiguous extreme end forms.
"""
import bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from math import sin,cos,tau
ROOT="B020 · 阶梯教室 · w299166888";COL="B020 · 阶梯教室实见屋面对组";Z=7.04
NW=Vector((211.325,255.255));NE=Vector((236.513,255.446));SW=Vector((211.471,236.761));U=(NE-NW).normalized();V=(SW-NW).normalized()
FIELDS=(("阶梯教室屋面 · 西侧实见三对",tuple((u,d)for u in (2.8,4.9,7.0) for d in (2.9,5.5))),("阶梯教室屋面 · 东侧实见六对",tuple((u,d)for u in (12.,14.,16.,18.,20.,22.) for d in (1.8,4.3))))
W=1.14;H=.31;IN=.34;OUT=.51
def pt(u,d,z):
 q=NW+U*u+V*d;return Vector((q.x,q.y,z))
def ray(s,d,u,v):
 ok,p,n,i,o,m=s.ray_cast(d,pt(u,v,15),Vector((0,0,-1)),distance=15)
 assert ok;return o,p
def bvh(o):
 return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(f.vertices)for f in o.data.polygons],all_triangles=False)
def mat(n,c):
 m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True;m.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value=(*c,1);return m
def make(c,name,centres,light,dark):
 vs=[];fs=[];ids=[]
 for u,d in centres:
  i=len(vs)
  # A square pale shallow closed unit and smaller dark central top face.
  for z in (Z,Z+H):
   for x,y in ((-W/2,-W/2),(W/2,-W/2),(W/2,W/2),(-W/2,W/2)):vs.append(pt(u+x,d+y,z))
  for x,y in ((-IN,-IN),(IN,-IN),(IN,IN),(-IN,IN)):vs.append(pt(u+x,d+y,Z+H))
  for q in ((0,3,2,1),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):
   fs.append(tuple(i+j for j in q));ids.append(0)
  for j in range(4):
   k=(j+1)%4;fs.append(tuple(i+x for x in (4+j,4+k,8+k,8+j)));ids.append(0)
  fs.append(tuple(i+j for j in (8,9,10,11)));ids.append(1)
 m=bpy.data.meshes.new(name);m.from_pydata(vs,[],fs);m.update();m.materials.append(light);m.materials.append(dark)
 for f,i in zip(m.polygons,ids):f.material_index=i
 bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0;bm.to_mesh(m);bm.free()
 o=bpy.data.objects.new(name,m);c.objects.link(o);o["依据"]="两个版本屋面轮廓相对配准、西三对东六对可辨；名义估配，设备用途未确认。";return o
def apply(s):
 assert COL not in bpy.data.collections
 d=bpy.context.evaluated_depsgraph_get()
 for n,centres in FIELDS:
  for u,v in centres:
   for x,y in ((0,0),(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)):
    o,p=ray(s,d,u+x,v+y);assert o.name==ROOT and abs(p.z-Z)<.004,(u,v,o.name,p.z)
 c=bpy.data.collections.new(COL);s.collection.children.link(c)
 light=mat("阶梯教室屋面 · 浅色名义外壳",(.73,.73,.68));dark=mat("阶梯教室屋面 · 暗色中央",(.30,.32,.30))
 for n,cs in FIELDS:make(c,n,cs,light,dark)
 bpy.context.view_layer.update();return check(s)
def check(s):
 c=bpy.data.collections[COL];assert len(c.objects)==2
 d=bpy.context.evaluated_depsgraph_get();roof=bvh(s.objects[ROOT]);support=0;live=0;neg=0
 for n,centres in FIELDS:
  o=s.objects[n];bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges)and bm.calc_volume(signed=True)>0;bm.free()
  for u,v in centres:
   for x,y in ((0,0),(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)):
    p,*_=roof.ray_cast(pt(u+x,v+y,15),Vector((0,0,-1)),15);assert p and abs(p.z-Z)<.004;support+=1
    o,p=ray(s,d,u+x,v+y);assert o.name==n and abs(p.z-Z-H)<.004;live+=1
 for u,v in ((1,11),(4,13),(7,15),(10,12),(13,13),(17,15),(20,12),(23,14)):
  o,p=ray(s,d,u,v);assert o.name==ROOT and abs(p.z-Z)<.004;neg+=1
 r={"editable_meshes":2,"persistent_pairs":9,"nominal_forms":18,"old_support_probes":support,"native_top_probes":live,"original_open_roof_probes":neg}
 print("B020 ROOF PAIRS",r,flush=True);return r
