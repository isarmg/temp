"""B014 north-wing west-facing undercroft from 104/r. Reversible local correction."""
import bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_dorm14_northwing_inner_glazing104 import comps,faces
GROUP="B014 · 学14北翼西外墙104 · 首层实墙悬挑"
TAG="dorm14_west_undercroft104"
MASK="学14西外墙104近三跨 · 可恢复遮罩"
ROOT="B014 · 学14楼 · w244249225"
A=Vector((1.183,210.775,0));B=Vector((.71,226.507,0));U=(B-A).normalized();N=Vector((-U.y,U.x,0));Z=Vector((0,0,1));L=(B-A).length
SKIRT="翼端封窗下 · 连续厚红砖裙.001"
WALL="庭院墙体 · 暖红砖薄壳.001"
SUFFIX={"暗口":1,"玻璃":1,"竖扇":3,"横扇":3,"外挑窗台":1,"旧窗护栏":13,"护栏横撑":4}
SRC="https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/"
SOURCE=SRC+"63820823/imgs/mobile_r.jpg；"+SRC+"63820822/imgs/mobile_l.jpg"
NAMES=("学14西外墙104 · 余段历史砖裙","学14西外墙104 · 悬挑浅色底面")
def pt(s,d,z):return A+U*s+N*d+Z*z
def root(scene):
 o=scene.objects[ROOT];assert (o.get("档案编号"),o.get("地图ID"))==("B014","w244249225")
 pts=[o.matrix_world@v.co for v in o.data.vertices]
 for p in(A,B):assert min((Vector((q.x,q.y,0))-p).length for q in pts)<.003
 return o
def selections(scene):
 root(scene);out={}
 for key,per in SUFFIX.items():
  name="翼端横排封窗 · "+key+".001";o=scene.objects[name];assert o.parent==scene.objects[ROOT]
  pts=[o.matrix_world@v.co-A for v in o.data.vertices];first=[]
  for c in comps(o):
   p=[pts[i]for i in c];ss=[x.dot(U)for x in p];dd=[x.dot(N)for x in p];zz=[x.z for x in p]
   if min(ss)>0.2 and max(ss)<15.6 and min(dd)>.05 and max(dd)<.4 and min(zz)>.95 and max(zz)<2.9:first.append((min(c),c,min(ss),max(ss)))
  assert len(first)==9*per,(key,len(first))
  # Original batch order starts north, then moves toward near south corner;
  # select complete final three original bays, not arbitrary vertices by x.
  last=sorted(first)[-3*per:];assert max(v[3]for v in last)<5.45 and min(v[2]for v in last)<.7
  sel={v for _,c,_,_ in last for v in c};fp={p.index for p in o.data.polygons if all(i in sel for i in p.vertices)}
  assert fp and all(not any(i in sel for i in p.vertices)or p.index in fp for p in o.data.polygons)
  out[name]=(sel,fp,len(last))
 o=scene.objects[SKIRT];pts=[o.matrix_world@v.co-A for v in o.data.vertices];sel=set();n=0
 for c in comps(o):
  p=[pts[i]for i in c];s=[x.dot(U)for x in p];d=[x.dot(N)for x in p];z=[x.z for x in p]
  if min(s)>-.006 and max(s)<L+.006 and min(d)>-.01 and max(d)<.25 and min(z)>.49 and max(z)<1.19:sel.update(c);n+=1
 assert n==1
 fp={p.index for p in o.data.polygons if all(i in sel for i in p.vertices)}
 assert fp and all(not any(i in sel for i in p.vertices)or p.index in fp for p in o.data.polygons)
 out[SKIRT]=(sel,fp,n)
 return out
def box(a,b,d0,d1,z0,z1):
 v=[pt(s,d,z)for z in(z0,z1)for s,d in ((a,d0),(b,d0),(b,d1),(a,d1))]
 f=((0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))
 return v,f
def geom():
 # Preserve far lower skirt approximately at its actual old coordinates;
 # the near 5.30m exposed wall is the old wall, not a new flat cover.
 return (box(5.33,L,.008,.239,.51,1.17),box(.025,L-.025,.0902,.237,3.391,3.421))
def bvh(o,eval=False):
 if eval:o=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
 return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(p.vertices)for p in o.data.polygons])
def apply(scene):
 assert not bpy.data.collections.get(GROUP)
 c=bpy.data.collections.new(GROUP);scene.collection.children.link(c);c["证据"]=SOURCE
 c["限制"]="只校正北翼西向外短面近角三跨首层实墙，原二层以上保留；加可见浅色悬挑底面，深度按旧上裙面名义边界，不宣称现场悬挑实际深度。远端门及树遮范围不猜。"
 for name,(sel,fp,n) in selections(scene).items():
  o=scene.objects[name];assert not o.modifiers
  g=o.vertex_groups.new(name=MASK);g.add(sorted(sel),1,"REPLACE");m=o.modifiers.new(MASK,"MASK");m.vertex_group=g.name;m.invert_vertex_group=True
 mat=bpy.data.materials.get("学14西外墙104 · 浅灰底面")or bpy.data.materials.new("学14西外墙104 · 浅灰底面");mat.diffuse_color=(.62,.60,.54,1);mat.use_nodes=True;n=mat.node_tree.nodes["Principled BSDF"];n.inputs["Base Color"].default_value=mat.diffuse_color;n.inputs["Roughness"].default_value=.78
 for name,(v,f),ma in zip(NAMES,geom(),(scene.objects[SKIRT].data.materials[0],mat)):
  mesh=bpy.data.meshes.new(name);mesh.from_pydata(v,[],f);mesh.update();bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(mesh);bm.free()
  o=bpy.data.objects.new(name,mesh);c.objects.link(o);mesh.materials.append(ma);o[TAG]=True;o["证据"]=SOURCE
 bpy.context.view_layer.update();return check(scene)
def check(scene):
 c=bpy.data.collections[GROUP];assert {o.name for o in c.objects}==set(NAMES)
 count=removed=remain=0;dg=bpy.context.evaluated_depsgraph_get()
 seldata=selections(scene)
 for name,(sel,fp,n) in seldata.items():
  o=scene.objects[name];g=o.vertex_groups[MASK];m=o.modifiers[MASK];assert len(o.modifiers)==1 and m.type=="MASK"and m.invert_vertex_group and m.vertex_group==g.name and m.show_render and m.show_viewport
  assert {v.index for v in o.data.vertices if any(x.group==g.index and x.weight>.5 for x in v.groups)}==sel
  ev=o.evaluated_get(dg).data;assert faces(ev,ev.polygons)==faces(o.data,[p for p in o.data.polygons if p.index not in fp])
  count+=n;removed+=len(fp);remain+=len(ev.polygons)
 obs=[scene.objects[n]for n in NAMES]
 for o,(v,f)in zip(obs,geom()):
  assert o.get(TAG)and o.visible_get()and not o.hide_render and all((o.matrix_world@a.co-b).length<.0001 for a,b in zip(o.data.vertices,v))
  bm=bmesh.new();bm.from_mesh(o.data)
  try:assert all(e.is_manifold for e in bm.edges)and bm.calc_volume(signed=True)>0
  finally:bm.free()
 wall=bvh(scene.objects[WALL],True);glass=bvh(scene.objects["翼端横排封窗 · 玻璃.001"],True);old=[bvh(scene.objects[n],True)for n in seldata];near=far=upper=soffit=0
 def depth(t,s,z):
  q=t.ray_cast(pt(s,.8,z),-N,1)[0];return None if q is None else (q-A).dot(N)
 for s in (.8,1.5,2.2,2.9,3.6,4.3,5.0):
  for z in (1.3,1.75,2.2,2.6):
   assert abs(depth(wall,s,z)-.09)<.002 and all(depth(t,s,z)is None for t in old);near+=1
  for z in (4.86,7.77,10.68,13.59):
   assert abs(depth(glass,s,z)-.174)<.002;upper+=1
 for s in (6.21,7.87,9.53,11.19,12.85,14.51):
  assert abs(depth(glass,s,1.95)-.174)<.002;far+=1
 t=bvh(obs[1])
 for s in (.5,2,4,6,8,10,12,14,15):
  p=t.ray_cast(pt(s,.165,2.8),Z,1)[0];assert p is not None and abs(p.z-3.391)<.002;soffit+=1
 return {"blank_length_m":5.3,"soffit_length_m":round(L-.05,3),"new_meshes":2,"masked_components":count,"masked_faces":removed,"unchanged_eval_faces":remain,"blank_rays":near,"upper_preserved_rays":upper,"far_preserved_rays":far,"soffit_rays":soffit}
