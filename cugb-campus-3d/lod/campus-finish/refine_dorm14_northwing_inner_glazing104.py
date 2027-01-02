"""B014 photo-confirmed north inner wing: replace only two erroneous flat-window bays.
Raw legacy geometry is preserved under an exact reversible component mask."""
import bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_dorm9_se_lower2025 import satellite_overlay
GROUP="B014 · 学14北翼内庭104 · 连续封窗校正"
TAG="dorm14_northwing_inner_glazing104_20270102"
MASK="学14北翼104实见两跨 · 可恢复离散窗遮罩"
ROOT="B014 · 学14楼 · w244249225"
PREF="庭内离散矩形墙窗 · "
SHAPES={"暗口":10,"玻璃":10,"竖扇":30,"横扇":30,"外挑窗台":10,"旧窗护栏":30,"护栏横撑":8}
NAMES=("学14北翼104 · 暖红连续裙面","学14北翼104 · 蓝灰连续封窗","学14北翼104 · 浅灰上下分格","学14北翼104 · 首层通透格栅")
SAT="S2B_50TMK_20260923_0_L2A"
A=Vector((1.183,210.775,0));B=Vector((16.999,211.247,0));U=(B-A).normalized();Z=Vector((0,0,1));N=U.cross(Z)
SRC="https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/"
SOURCE=SRC+"63820823/imgs/mobile_r.jpg；"+SRC+"63820822/imgs/mobile_l.jpg；https://www.cugb.edu.cn/u/cms/www/202603/24085558081v.jpg"
LO,HI=.22,6.23;ROWS=tuple(1.95+2.91*i for i in range(5));PANES=8
def pt(s,d,z):return A+U*s+N*d+Z*z
def comps(o):
 links=[set()for v in o.data.vertices]
 for e in o.data.edges:
  a,b=e.vertices;links[a].add(b);links[b].add(a)
 left=set(range(len(links)))
 while left:
  a=left.pop();todo=[a];c=[a]
  while todo:
   for j in links[todo.pop()]&left:left.remove(j);todo.append(j);c.append(j)
  yield c
def root(scene):
 o=scene.objects[ROOT];assert (o.get("档案编号"),o.get("地图ID"))==("B014","w244249225")
 pts=[o.matrix_world@v.co for v in o.data.vertices]
 for p in (A,B):assert min((Vector((q.x,q.y,0))-p).length for q in pts)<.003
 return o
def selections(scene):
 root(scene);out={}
 for suffix,wanted in SHAPES.items():
  o=scene.objects[PREF+suffix];assert o.parent==scene.objects[ROOT]
  pts=[o.matrix_world@v.co-A for v in o.data.vertices];sel=set();count=0
  for c in comps(o):
   v=[pts[i]for i in c];s=[p.dot(U)for p in v];d=[p.dot(N)for p in v];z=[p.z for p in v]
   if min(s)>.75 and max(s)<6.0 and min(d)>.05 and max(d)<.31 and min(z)>.95 and max(z)<14.1:
    sel.update(c);count+=1
  polys={p.index for p in o.data.polygons if all(v in sel for v in p.vertices)}
  assert count==wanted and polys and all(not any(v in sel for v in p.vertices)or p.index in polys for p in o.data.polygons),(suffix,count)
  out[o.name]=(sel,polys,count)
 return out
class Mesh:
 def __init__(self):self.v=[];self.f=[]
 def box(self,a,b,d0,d1,z0,z1):
  assert a<b and d0<d1 and z0<z1
  i=len(self.v);self.v.extend(tuple(pt(u,d,z))for z in (z0,z1)for u,d in ((a,d0),(b,d0),(b,d1),(a,d1)))
  # U,N axes form left-handed system, reverse conventional outward faces.
  self.f.extend(tuple(i+j for j in t)for t in ((0,1,2,3),(7,6,5,4),(4,5,1,0),(5,6,2,1),(6,7,3,2),(7,4,0,3)))
def geometry():
 skin,glass,frame,rail=[Mesh()for _ in range(4)];pitch=(HI-LO)/PANES
 for k,z in enumerate(ROWS):
  skin.box(LO,HI,.091,.178,.852 if k==0 else z-1.44,z-.81)
  for j in range(PANES):
   a=LO+j*pitch;b=a+pitch
   glass.box(a+.028,b-.028,.112,.153,z-.755,z+.326)
   glass.box(a+.028,b-.028,.112,.153,z+.393,z+.755)
  for j in range(PANES+1):
   u=LO+j*pitch;frame.box(u-.021,u+.021,.154,.187,z-.81,z+.81)
  for a,b in ((z-.81,z-.758),(z+.329,z+.390),(z+.758,z+.81)):
   frame.box(LO,HI,.154,.187,a,b)
  if k==0:
   for j in range(26):
    u=LO+.06+(HI-LO-.12)*j/25;rail.box(u-.012,u+.012,.205,.237,z-.735,z+.735)
   for zz in (z-.72,z-.25,z+.25,z+.72):rail.box(LO,HI,.205,.238,zz-.015,zz+.015)
 return skin,glass,frame,rail
def tree(o,dg=None):
 e=o.evaluated_get(dg)if dg else o
 return BVHTree.FromPolygons([e.matrix_world@v.co for v in e.data.vertices],[tuple(p.vertices)for p in e.data.polygons])
def faces(mesh,polys):
 return sorted((tuple(sorted(tuple(round(x,6)for x in mesh.vertices[v].co)for v in p.vertices)),p.material_index)for p in polys)
def apply(scene):
 assert bpy.data.collections.get(GROUP) is None;orig=selections(scene)
 c=bpy.data.collections.new(GROUP);scene.collection.children.link(c);c["依据"]=SOURCE
 c["限制"]="只校正北翼内侧靠西两旧轴的五排实际所见连续玻璃及暖红裙；旧外机仅保留，不补树后未知。旧窗组件可恢复，原楼不切不移。"
 for name,(sel,_,_) in orig.items():
  o=scene.objects[name];assert o.vertex_groups.get(MASK) is None and o.modifiers.get(MASK) is None and not o.modifiers
  g=o.vertex_groups.new(name=MASK);g.add(sorted(sel),1.0,"REPLACE")
  m=o.modifiers.new(MASK,"MASK");m.vertex_group=g.name;m.invert_vertex_group=True;m.show_viewport=True;m.show_render=True
 mats=tuple(scene.objects[n].data.materials[0]for n in ("翼端封窗下 · 连续厚红砖裙.001","翼端横排封窗 · 玻璃.001","翼端横排封窗 · 竖扇.001","翼端横排封窗 · 旧窗护栏.001"))
 for name,g,mat in zip(NAMES,geometry(),mats):
  me=bpy.data.meshes.new(name);me.from_pydata(g.v,[],g.f);me.update();o=bpy.data.objects.new(name,me);c.objects.link(o);me.materials.append(mat);o[TAG]=True;o["依据"]=SOURCE
 bpy.context.view_layer.update();return check(scene)
def check(scene):
 orig=selections(scene);c=bpy.data.collections[GROUP];assert {o.name for o in c.objects}==set(NAMES)
 dg=bpy.context.evaluated_depsgraph_get();pieces=removed=remain=0
 for name,(sel,fp,count) in orig.items():
  o=scene.objects[name];g=o.vertex_groups[MASK];m=o.modifiers[MASK]
  assert len(o.modifiers)==1 and m.type=="MASK" and m.invert_vertex_group and m.show_viewport and m.show_render and m.vertex_group==g.name
  assert {v.index for v in o.data.vertices if any(a.group==g.index and a.weight>.5 for a in v.groups)}==sel
  ev=o.evaluated_get(dg).data
  assert len(ev.vertices)==len(o.data.vertices)-len(sel) and len(ev.polygons)==len(o.data.polygons)-len(fp)
  assert faces(ev,ev.polygons)==faces(o.data,[p for p in o.data.polygons if p.index not in fp]),name
  pieces+=count;removed+=len(fp);remain+=len(ev.polygons)
 obs=[scene.objects[n]for n in NAMES];gs=geometry();ts=[]
 for o,g in zip(obs,gs):
  assert o.get(TAG) and o.visible_get() and len(o.data.vertices)==len(g.v)
  assert all((o.matrix_world@v.co-Vector(p)).length<.0001 for v,p in zip(o.data.vertices,g.v))
  bm=bmesh.new();bm.from_mesh(o.data)
  try:assert all(e.is_manifold for e in bm.edges)and bm.calc_volume(signed=True)>0
  finally:bm.free()
  ts.append(tree(o,dg))
 wall=tree(scene.objects["庭院墙体 · 暖红砖薄壳"],dg);ray=oldr=controls=0
 def depth(t,u,z):
  p=t.ray_cast(pt(u,.70,z),-N,.9)[0]
  return None if p is None else (p-A).dot(N)
 pitch=(HI-LO)/PANES
 for z in ROWS:
  for j in range(PANES):
   u=LO+(j+.5)*pitch
   assert abs(depth(ts[1],u,z)-.153)<.0003 and abs(depth(ts[1],u,z+.56)-.153)<.0003
   assert abs(depth(wall,u,z)-.090)<.0003;oldr+=1;ray+=2
  for j in range(PANES+1):
   u=LO+j*pitch;assert abs(depth(ts[2],u,z)-.187)<.0003;ray+=1
  for u in (1.0,3.0,5.0):
   assert abs(depth(ts[0],u,z-.91)-.178)<.0003;ray+=1
 for j in range(26):
  u=LO+.06+(HI-LO-.12)*j/25;assert abs(depth(ts[3],u,ROWS[0])-.237)<.0003;ray+=1
 oldglass=tree(scene.objects[PREF+"玻璃"],dg)
 for u in (7.85,8.10,10.70):
  for z in (1.73,4.64,7.55,10.46,13.37):
   assert depth(oldglass,u,z) is not None and all(depth(t,u,z)is None for t in ts);controls+=1
 near=trim=wire=refs=0
 for o,t,g in zip(obs,ts,gs):
  lo=[min(p[k]for p in g.v)for k in range(3)];hi=[max(p[k]for p in g.v)for k in range(3)]
  for old in scene.objects:
   if old in obs or old.type!="MESH"or old.hide_viewport or old.hide_render:continue
   bb=[old.matrix_world@Vector(q)for q in old.bound_box]
   if any(max(q[k]for q in bb)<lo[k]or min(q[k]for q in bb)>hi[k]for k in range(3)):continue
   if old.name==SAT:assert satellite_overlay(old);refs+=1;continue
   ov=t.overlap(tree(old,dg))
   if ov and o==obs[0] and old.name=="庭内层间浅色窄滴水线":
    # The original long drip line stays visible beyond this section; new
    # solid red skirt intentionally embeds its local exposed part.
    for ia,ib in ov:
     p=old.evaluated_get(dg).data.polygons[ib]
     q=[old.matrix_world@old.evaluated_get(dg).data.vertices[k].co-A for k in p.vertices]
     assert min(x.dot(U)for x in q)<6.24 and max(x.dot(U)for x in q)>.21 and all(.0<x.dot(N)<.15 for x in q)
    trim+=len(ov);continue
   if ov and o==obs[0] and old.name=="庭面可见外机 · 布点估设 · 外露回路线示意":
    for ia,ib in ov:
     p=old.evaluated_get(dg).data.polygons[ib]
     q=[old.matrix_world@old.evaluated_get(dg).data.vertices[k].co-A for k in p.vertices]
     assert all(.75<x.dot(U)<6.24 and .11<x.dot(N)<.24 for x in q)
    wire+=len(ov);continue
   assert not ov,(o.name,old.name,len(ov));near+=1
 mods=[scene.objects[n].modifiers[MASK]for n in orig]
 try:
  for m in mods:m.show_viewport=False
  bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();restored=0
  for name in orig:
   o=scene.objects[name];ev=o.evaluated_get(dg).data
   assert len(ev.vertices)==len(o.data.vertices)and faces(ev,ev.polygons)==faces(o.data,o.data.polygons)
   restored+=len(ev.polygons)
 finally:
  for m in mods:m.show_viewport=True
  bpy.context.view_layer.update()
 return {"new_meshes":4,"confirmed_glazed_rows":len(ROWS),"estimated_length_m":HI-LO,"reversible_mask_objects":len(orig),"masked_components":pieces,"masked_faces":removed,"unchanged_faces":remain,"restored_faces":restored,"physical_wall_rays":oldr,"visible_geometry_rays":ray,"unmodified_far_old_window_rays":controls,"ordinary_neighbor_clear":near,"known_drip_embedded_pairs":trim,"known_old_wire_mount_pairs":wire,"reference_pairs":refs}
