"""B014 two further visible north-east wall louver banks, two opposing views."""
import bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_dorm14_north import Facade, PREFIX, COL, VENTS, vent_material
from refine_dorm9_se_lower2025 import satellite_overlay
GROUP='学14东北096 · 两组实见楼脚百叶'
TAG='学14北面096东端百叶'
NAMES=tuple('学14东北百叶096 · '+k for k in('暗灰背面','浅灰框架','实斜百叶'))
P1='https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820815/imgs/mobile_l.jpg'
P2='https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820816/imgs/mobile_f.jpg'
SKIRT=PREFIX+'红褐窗下墙';SAT='S2B_50TMK_20260923_0_L2A'
SPANS=((25.69,27.21),(21.39,23.31))
BOTTOM=.085;TOP=1.044;ROWS=15;Z=Vector((0,0,1))
class Mesh:
 def __init__(self):self.v=[];self.f=[]
 def box(self,f,a,b,d0,d1,z0,z1,fall=0):
  k=len(self.v);self.v.extend(f.p(s,d,z-fall*(d==d1))for z in(z0,z1)for s,d in((a,d0),(b,d0),(b,d1),(a,d1)))
  self.f.extend(tuple(k+i for i in q)for q in((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)))
 def emit(self,c,name,mat):
  me=bpy.data.meshes.new(name);me.from_pydata(self.v,[],self.f);me.update();bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free();o=bpy.data.objects.new(name,me);c.objects.link(o);o[TAG]=True;o['依据']=P1+' ; '+P2;me.materials.append(mat)
def tree(o,dg):
 e=o.evaluated_get(dg);return BVHTree.FromPolygons([e.matrix_world@v.co for v in e.data.vertices],[tuple(p.vertices)for p in e.data.polygons])
def geometry(f):
 back,frame,slats=[Mesh()for _ in NAMES]
 for a,b in SPANS:
  mid=(a+b)/2
  back.box(f,a,b,.1055,.143,BOTTOM,TOP)
  for z in(BOTTOM,TOP-.043):frame.box(f,a,b,.136,.205,z,z+.043)
  for s in(a+.019,mid,b-.019):frame.box(f,s-.019,s+.019,.137,.207,BOTTOM+.044,TOP-.044)
  for j in range(ROWS):
   z=BOTTOM+.073+j*.057
   for x,y in((a+.043,mid-.022),(mid+.022,b-.043)):
    slats.box(f,x,y,.148,.206,z,z+.025,.013)
 return back,frame,slats
def pre(scene):
 f=Facade(scene);assert len(bpy.data.collections[COL].objects)==23
 dg=bpy.context.evaluated_depsgraph_get();w=tree(scene.objects[SKIRT],dg);count=0
 for a,b in SPANS:
  assert a>max(q[1]for q in VENTS)
  for t in(.12,.41,.63,.86):
   for z in(.18,.36,.61,.86,1.02):
    p=w.ray_cast(f.p(a+(b-a)*t,.4,z),-f.n,.5)[0];assert p is not None and abs(f.point(p)[1]-.106)<.0002;count+=1
 return f,count
def authenticated(scene):
 f=Facade(scene);c=bpy.data.collections[GROUP];assert {o.name for o in c.objects}==set(NAMES)
 obs=[scene.objects[n]for n in NAMES]
 for o,p in zip(obs,geometry(f)):
  assert o.get(TAG)and o.visible_get()and o['依据']==P1+' ; '+P2 and len(o.data.vertices)==len(p.v)
  assert all((o.matrix_world@v.co-q).length<.0001 for v,q in zip(o.data.vertices,p.v))
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0;bm.free()
 return f,obs
def legacy_native_foot(scene,f,s):
 """Only original known s26.3 historically unoccupied foot probe is affected.
 Verify actual new physical hit and geometry, then run its real old probe with
 exactly these three new named meshes temporarily out of the view layer."""
 assert s==26.3
 ff,obs=authenticated(scene);assert (ff.a-f.a).length<1e-6
 dg=bpy.context.evaluated_depsgraph_get();origin=f.p(s,.15,.45)
 hit=scene.ray_cast(dg,origin,-Z,distance=.70)
 assert hit[0] and hit[4] in obs and hit[1].z>.17,(s,hit[1],hit[4])
 saved=[o.hide_viewport for o in obs];assert not any(saved)
 try:
  for o in obs:o.hide_viewport=True
  bpy.context.view_layer.update()
  result=scene.ray_cast(bpy.context.evaluated_depsgraph_get(),origin,-Z,distance=.70)
 finally:
  for o,b in zip(obs,saved):o.hide_viewport=b
  bpy.context.view_layer.update()
 assert all(o.visible_get()for o in obs)
 return result
def apply(scene):
 assert not bpy.data.collections.get(GROUP);f,_=pre(scene);c=bpy.data.collections.new(GROUP);scene.collection.children.link(c);c['范围']='096/l与097/f同位可见的东北两组楼脚灰百叶，尺寸估配非实测，不推内部用途、未核更多远端百叶。'
 mats=(bpy.data.materials['门窗阴影凹槽'],vent_material(),vent_material())
 for p,name,m in zip(geometry(f),NAMES,mats):p.emit(c,name,m)
 bpy.context.view_layer.update();return check(scene)
def check(scene):
 f,n=pre(scene);_,obs=authenticated(scene);dg=bpy.context.evaluated_depsgraph_get();ts=[tree(o,dg)for o in obs];r=0
 for a,b in SPANS:
  mid=(a+b)/2
  for s in(a+(b-a)*.19,a+(b-a)*.34,a+(b-a)*.66,a+(b-a)*.81):
   for j in range(ROWS):
    # actual forward scene louver blade, and actual deep recess in gap
    z=BOTTOM+.073+j*.057+.006
    h,p,_,_,o,_=scene.ray_cast(dg,f.p(s,.35,z),-f.n,distance=.4);assert h and o==obs[2]and .205<f.point(p)[1]<.207,(s,z,o.name if h else None);r+=1
    z+=.031
    h,p,_,_,o,_=scene.ray_cast(dg,f.p(s,.35,z),-f.n,distance=.4);assert h and o==obs[0]and .142<f.point(p)[1]<.144,(s,z,o.name if h else None);r+=1
  for s in(a+.015,mid,b-.015):
   h,p,_,_,o,_=scene.ray_cast(dg,f.p(s,.35,.6),-f.n,distance=.4);assert h and o==obs[1];r+=1
  for s in(a-.06,b+.06):
   for z in(.25,.55,.90):
    h,p,_,_,o,_=scene.ray_cast(dg,f.p(s,.35,z),-f.n,distance=.4);assert h and o.name==SKIRT;r+=1
 foot=scene.ray_cast(dg,f.p(26.3,.15,.45),-Z,distance=.70)
 assert foot[0] and foot[4] in obs and foot[1].z>.17;r+=1
 zero=contacts=refs=0
 parts=geometry(f); bb_new=[([min(q[k]for q in p.v)for k in range(3)],[max(q[k]for q in p.v)for k in range(3)])for p in parts]
 for o in scene.objects:
  if o in obs or o.type!='MESH'or o.hide_render or o.hide_viewport:continue
  bb=[o.matrix_world@Vector(q)for q in o.bound_box]
  for i,p in enumerate(parts):
   lo,hi=bb_new[i]
   if any(max(q[k]for q in bb)<lo[k]or min(q[k]for q in bb)>hi[k]for k in range(3)):continue
   if o.name==SAT:assert satellite_overlay(o);refs+=1;continue
   ov=ts[i].overlap(tree(o,dg))
   if o.name==SKIRT and i==0:
    assert ov and abs(min(f.point(q)[1]for q in p.v)-.1055)<1e-5;contacts+=1
   else:assert not ov,(NAMES[i],o.name,len(ov));zero+=1
 assert contacts==1
 return {'new_meshes':3,'visible_banks':2,'louver_slats':2*2*ROWS,'old_wall_support_rays':n,'real_scene_louver_clearance_rays':r,'physical_zero':zero,'exact_wall_microcontact':contacts,'reference_pairs':refs,'new_foot_probe_height_m':round(foot[1].z,4)}
