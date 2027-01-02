"""B028 NE corner: six real north-facing glazed returns, replace old red reveals."""
import bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_dorm16_north import frame,COL,ROW_Z,SASH,MATS
GROUP="B028 · 学16东北角085-086 · 六层转角封窗"
TAG="dorm16_ne_glazed_return085"
MASK="学16东北角085 · 可恢复红侧返遮罩"
NAMES=("学16东北085 · 六层侧回暗底","学16东北085 · 六层侧回玻璃","学16东北085 · 六层浅灰转角框","学16东北085 · 首层可见侧回格栅")
SOURCE="https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820804/imgs/mobile_l.jpg；https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820805/imgs/mobile_b.jpg；https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820806/imgs/mobile_f.jpg"
def components(o):
 adj=[set()for v in o.data.vertices]
 for e in o.data.edges:
  a,b=e.vertices;adj[a].add(b);adj[b].add(a)
 rem=set(range(len(adj)))
 while rem:
  a=rem.pop();todo=[a];out=[a]
  while todo:
   q=todo.pop()
   for b in adj[q]&rem:rem.remove(b);todo.append(b);out.append(b)
  yield out
def source(scene):
 r,w=frame(scene);e=w["东侧转角"];c=bpy.data.collections[COL]
 o,=[o for o in c.objects if "东侧转角"in o.name and "红砖侧返"in o.name]
 pts=[o.matrix_world@v.co-e.a for v in o.data.vertices];sel=set();n=0
 for comp in components(o):
  p=[pts[i]for i in comp];ss=[x.dot(e.u)for x in p];dd=[x.dot(e.out)for x in p]
  if min(ss)>.055 and max(ss)<.145 and min(dd)>-.023 and max(dd)<.395:sel.update(comp);n+=1
 assert n==6 and len(sel)==48,(n,len(sel))
 fp={p.index for p in o.data.polygons if all(i in sel for i in p.vertices)}
 assert len(fp)==36 and all(not any(i in sel for i in p.vertices)or p.index in fp for p in o.data.polygons)
 return r,e,o,sel,fp
class Mesh:
 def __init__(self):self.v=[];self.f=[]
 def box(self,e,s0,s1,d0,d1,z0,z1):
  assert s0<s1 and d0<d1 and z0<z1
  n=len(self.v);self.v.extend(e.point(s,d,z)for z in(z0,z1)for s,d in((s0,d0),(s1,d0),(s1,d1),(s0,d1)))
  self.f.extend(tuple(n+i for i in a)for a in((0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)))
def geometry(e):
 dark,glass,frames,grille=[Mesh()for _ in range(4)]
 for i,z in enumerate(ROW_Z):
  t=z+1.21;hi=z+SASH
  dark.box(e,.110,.139,-.006,.326,z+.04,hi-.015)
  for a,b in ((.039,.174),(.188,.333)):
   for lo,up in((z+.068,t-.023),(t+.023,hi-.048)):
    glass.box(e,.076,.099,a,b,lo,up)
  for a,b in((.021,.038),(.174,.188),(.333,.349)):
   frames.box(e,.054,.075,a,b,z+.04,hi-.011)
  for lo,up in ((z+.040,z+.067),(t-.023,t+.023),(hi-.048,hi-.011)):
   frames.box(e,.054,.075,.021,.349,lo,up)
  if not i:
   for d in(.074,.137,.201,.264,.311):grille.box(e,.037,.050,d-.008,d+.008,z+.075,t-.048)
   grille.box(e,.036,.051,.038,.333,z+.53,z+.55)
 return dark,glass,frames,grille
def faces(m,ps):
 return sorted((tuple(sorted(tuple(round(x,6)for x in m.vertices[v].co)for v in p.vertices)),p.material_index)for p in ps)
def tree(o,eval=False):
 if eval:o=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
 return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(p.vertices)for p in o.data.polygons])
def apply(scene):
 r,e,o,sel,fp=source(scene);assert not o.modifiers and not bpy.data.collections.get(GROUP)
 g=o.vertex_groups.new(name=MASK);g.add(sorted(sel),1,"REPLACE");m=o.modifiers.new(MASK,"MASK");m.vertex_group=g.name;m.invert_vertex_group=True
 c=bpy.data.collections.new(GROUP);scene.collection.children.link(c);c["依据"]=SOURCE
 c["限制"]="只替换东北角原东向封窗近北端实红侧返的6件，保持旧东墙上/下窗裙与北长墙整段。新窄玻璃深度以原东面0.376m投影为锚，照片尺度非测绘；首层格栅代表可辨外观，不声称逐根实测。"
 mats=[bpy.data.materials[MATS[k]]for k in("base","glass","frame","frame")]
 for name,g,ma in zip(NAMES,geometry(e),mats):
  me=bpy.data.meshes.new(name);me.from_pydata(g.v,[],g.f);me.update();bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
  child=bpy.data.objects.new(name,me);c.objects.link(child);me.materials.append(ma);child.parent=r;child.matrix_parent_inverse=r.matrix_world.inverted();child[TAG]=True;child["依据"]=SOURCE
 bpy.context.view_layer.update();return check(scene)
def check(scene):
 r,e,o,sel,fp=source(scene);c=bpy.data.collections[GROUP];assert {x.name for x in c.objects}==set(NAMES)
 m=o.modifiers[MASK];g=o.vertex_groups[MASK];assert len(o.modifiers)==1 and m.type=="MASK"and m.invert_vertex_group and m.vertex_group==g.name and m.show_render and m.show_viewport
 assert {v.index for v in o.data.vertices if any(q.group==g.index and q.weight>.5 for q in v.groups)}==sel
 ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data;remain=len(ev.polygons);assert faces(ev,ev.polygons)==faces(o.data,[p for p in o.data.polygons if p.index not in fp])
 obs=[scene.objects[n]for n in NAMES];ts=[]
 for child,geom in zip(obs,geometry(e)):
  assert child.get(TAG)and child.parent==r and child.visible_get()and not child.hide_render and len(child.data.vertices)==len(geom.v)
  assert all((child.matrix_world@v.co-p).length<.0001 for v,p in zip(child.data.vertices,geom.v))
  bm=bmesh.new();bm.from_mesh(child.data)
  try:assert all(x.is_manifold for x in bm.edges)and bm.calc_volume(signed=True)>0
  finally:bm.free()
  ts.append(tree(child))
 old=tree(o,True);rays=controls=0
 def hit(t,d,z):
  p=e.point(-.8,d,z);q=t.ray_cast(p,e.u,1.0)[0]
  return None if q is None else (q-e.a).dot(e.u)
 for z in ROW_Z:
  for d in(.11,.23):
   for h in (.38,1.48):
    assert abs(hit(ts[1],d,z+h)-.076)<.002 and hit(old,d,z+h)is None;rays+=2
  for d in(.03,.181,.342):
   assert abs(hit(ts[2],d,z+.9)-.054)<.002;rays+=1
  # Far end original red side-return must remain solid.
  q=old.ray_cast(e.point(16.9,.2,z+.8),e.u,1)[0]
  assert q is not None and abs((q-e.a).dot(e.u)-(17.60-.039))<.002;controls+=1
 for d in(.074,.137,.201,.264,.311):
  assert abs(hit(ts[3],d,ROW_Z[0]+.8)-.037)<.002;rays+=1
 return {"new_meshes":4,"confirmed_return_rows":6,"masked_components":6,"masked_faces":len(fp),"unchanged_eval_faces":remain,"return_and_old_blank_rays":rays,"far_old_reveal_rays":controls}
