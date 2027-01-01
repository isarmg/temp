"""Evidence-backed west continuation of the existing B024 south lawn edge."""
import bpy,bmesh,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import refine_dorm9_lawn_edge as old
from refine_dorm9_se_lower2025 import satellite_overlay
GROUP='学9西南113 · 草床和低栅续段'
TAG='学9西南113草床'
SOURCE='校方113/6664805 b；115/6664803 b，独立同位观察，低栅西续，不推测端头'
ROOT='B024 · 学9楼 · w312370921';GROUND='OSM 校园地表';SAT='S2B_50TMK_20260923_0_L2A'
OLD=old.COL;WEST=49.;EAST=61.996;PITCH=old.PITCH
TOP=.08;BASE=-.0205;DEPTH=2.68
NAMES=tuple(GROUP+' · '+k for k in ('低草坪','浅灰石缘','透空尖头木栅','下横档','上横档'))
Z=Vector((0,0,1))
def coord(x,d,z):return Vector((x,old.edge(x)+d,z))
def tree(o,dg):
 e=o.evaluated_get(dg);return BVHTree.FromPolygons([e.matrix_world@v.co for v in e.data.vertices],[tuple(p.vertices)for p in e.data.polygons])
def geometry():
 a=[old.Faces()for _ in NAMES];a[0].prism(WEST,EAST,.094,DEPTH,BASE,TOP);a[1].prism(WEST,EAST,-.091,.091,BASE,old.CURB_TOP)
 n=math.floor((EAST-WEST)/PITCH);dx=(EAST-WEST)/n
 for j in range(n):a[2].picket(WEST+(j+.5)*dx,(.378,.370,.383,.375)[j%4])
 for i,(u,v)in enumerate(old.RAILS):a[3+i].prism(WEST,EAST,.009,.045,u,v)
 return a,n,dx
def pre(scene):
 root=scene.objects[ROOT];assert root.get('档案编号')=='B024'
 for q in((51.05,129.634,.04),(111.681,131.362,.04)):
  assert min((root.matrix_world@v.co-Vector(q)).length for v in root.data.vertices)<.003
 dg=bpy.context.evaluated_depsgraph_get();ground=tree(scene.objects[GROUND],dg)
 oldstone=tree(scene.objects[OLD+' · 石边'],dg);path=tree(scene.objects['学9／学15西侧 · 连续灰石步道与两个支口'],dg);r=0
 for i in range(41):
  x=WEST+.04+(EAST-WEST-.08)*i/40
  for d in(-.08,.00,.08,.16,1.0,2.6):
   p=coord(x,d,.29);q=ground.ray_cast(p,-Z,.5)[0];assert q is not None and abs(q.z+.02)<.0001
   assert oldstone.ray_cast(p,-Z,.5)[0]is None
   assert path.ray_cast(p,-Z,.5)[0]is None;r+=3
 q=oldstone.ray_cast(coord(62.01,0,.29),-Z,.5)[0];assert q is not None and abs(q.z-old.CURB_TOP)<.0001;r+=1
 assert abs(62.-EAST-.004)<.000001
 return r
def apply(scene):
 assert not bpy.data.collections.get(GROUP);pre(scene);c=bpy.data.collections.new(GROUP);scene.collection.children.link(c)
 c['范围']='实景低栅由已建x62向西的可见直段约13m；低草前床只覆盖可辨部分；端头未确不虚构回折。';c['依据']=SOURCE
 turf=bpy.data.materials.new(GROUP+' · 低草');turf.diffuse_color=(.18,.26,.075,1);turf.use_nodes=True
 b=turf.node_tree.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=.88;t=turf.node_tree.nodes.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=38.;r=turf.node_tree.nodes.new('ShaderNodeValToRGB');r.color_ramp.elements[0].color=(.115,.18,.057,1);r.color_ramp.elements[1].color=(.25,.33,.099,1);turf.node_tree.links.new(t.outputs['Fac'],r.inputs[0]);turf.node_tree.links.new(r.outputs['Color'],b.inputs['Base Color'])
 mats=[turf]+[scene.objects[OLD+' · '+q].data.materials[0]for q in('石边','低栅条','下横档','上横档')]
 parts,n,dx=geometry()
 for part,name,m in zip(parts,NAMES,mats):
  me=bpy.data.meshes.new(name);me.from_pydata(part.vertices,[],part.faces);me.update();bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free();o=bpy.data.objects.new(name,me);c.objects.link(o);o[TAG]=True;o['依据']=SOURCE;me.materials.append(m)
 bpy.context.view_layer.update();return check(scene)
def check(scene):
 n0=pre(scene);c=bpy.data.collections[GROUP];assert {o.name for o in c.objects}==set(NAMES);dg=bpy.context.evaluated_depsgraph_get()
 parts,n,dx=geometry();trees=[]
 for part,name in zip(parts,NAMES):
  o=scene.objects[name];assert o.get(TAG)and o.visible_get() and len(o.data.vertices)==len(part.vertices)
  assert all((o.matrix_world@v.co-Vector(p)).length<.0001 for v,p in zip(o.data.vertices,part.vertices))
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges)and bm.calc_volume(signed=True)>0;bm.free();trees.append(tree(o,dg))
 r=0
 for j in range(n):
  x=WEST+(j+.5)*dx
  for d,z,i in((.2,TOP,0),(1.4,TOP,0),(2.6,TOP,0),(0,old.CURB_TOP,1),(0,(.378,.370,.383,.375)[j%4],2),(.029,.203,3),(.029,.306,4)):
   a=trees[i].ray_cast(coord(x,d,.6),-Z,1)[0];assert a is not None and abs(a.z-z)<.00005,(x,d,i,a,z);r+=1
  assert trees[2].ray_cast(coord(x+.47*dx,0,.6),-Z,1)[0]is None;r+=1
  for d in(.20,1.40,2.60):
   ok,a,_,_,o,_=scene.ray_cast(dg,coord(x,d,.29),-Z,distance=.5)
   assert ok and o.name==NAMES[0] and abs(a.z-TOP)<.0001,(x,d,o.name if ok else None);r+=1
  assert trees[0].ray_cast(coord(x,-.12,.29),-Z,.5)[0]is None;r+=1
 assert not trees[0].overlap(trees[1]),'3mm real grass/curb joint'
 refs=contacts=zero=0
 for o in scene.objects:
  if o.type!='MESH'or o.get(TAG)or o.hide_viewport or o.hide_render:continue
  bb=[o.matrix_world@Vector(q)for q in o.bound_box]
  for i,part in enumerate(parts):
   v=part.vertices
   if any(max(q[k]for q in bb)<min(q[k]for q in v)or min(q[k]for q in bb)>max(q[k]for q in v)for k in range(3)):continue
   if o.name==SAT:assert satellite_overlay(o);refs+=1;continue
   overlap=trees[i].overlap(tree(o,dg))
   if o.name==GROUND and i in(0,1):
    assert overlap and abs(min(q[2]for q in v)-BASE)<1e-6;contacts+=1
   else:assert not overlap,(NAMES[i],o.name,len(overlap));zero+=1
 assert contacts==2
 legacy=check_old_geometry(scene,dg)
 return {'new_meshes':len(NAMES),'new_visible_fence_m':round(EAST-WEST,3),'new_grass_m2':round((EAST-WEST)*(DEPTH-.094),3),'new_pickets':n,'existing_edge_joint_mm':4.,'old_support_rays':n0,'new_physical_and_clearance_rays':r,'physical_collision_zero':zero,'exact_ground_contacts':contacts,'reference_pairs':refs,'old_lawn':legacy}
def check_old_geometry(scene,dg):
 # Independent actual old 35m segment geometry audit; no assertion on a
 # selective fixture's interior scene inventory. Full historical verifier
 # (including its 22-scene assertion) remains separately invoked unchanged.
 obs=[scene.objects[OLD+' · '+q]for q in('石边','低栅条','下横档','上横档')]
 assert all(o.visible_get()and o['实景依据']==old.PHOTO for o in obs)
 assert len(obs[1].data.vertices)==10*old.N
 ts=[tree(o,dg)for o in obs];step=(old.EAST-old.WEST)/old.N;r=0
 for j in range(old.N):
  x=old.WEST+(j+.5)*step
  def down(t,xx,off):return t.ray_cast(coord(xx,off,.7),-Z,1.)[0]
  assert abs(down(ts[0],x,0).z-old.CURB_TOP)<1e-5
  assert .365<down(ts[1],x,0).z<.386
  assert down(ts[1],x+.47*step,0)is None
  for t in ts[2:]:assert down(t,x,.029)is not None
  r+=5
 for x in(old.WEST-.10,old.EAST+.10):
  for t in ts:assert t.ray_cast(coord(x,0,.7),-Z,1.)[0]is None;r+=1
 if len(bpy.data.scenes)==22:
  legacy=old.check_dorm9_lawn_edge(scene)
  assert legacy['checks']==r
 return {'meshes':4,'pickets':old.N,'checks':r,'partial_length_m':old.EAST-old.WEST}
