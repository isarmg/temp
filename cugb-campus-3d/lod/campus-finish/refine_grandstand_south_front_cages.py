"""B095 east facade south low windows from registered frontal and independent panoramas."""
import bpy,bmesh
from refine_grandstand import CODE,KEY
from refine_grandstand_north_stair import footprint
from refine_grandstand_north_front_cages import OLDN,MASK as NORTH_MASK,sig,coords,WALL
from refine_grandstand_center_entry import MASK as CENTER_MASK
from build_east_gate import Batches
GROUP="B095 · 东正面南翼十五护栏窗"
MASK="B095 南翼实景十五窗可逆遮罩"
MARK="B095南翼实证新增"
SOURCE="2023 school frontal 21203608nt0w.jpg; 2026 school frontal 01143452m4f7.jpg; school panoramas 69066374/r,b and independent 69066373/r"
FRACS=(.01436,.03503,.05840,.07910,.10071,.12234,.14579,.16745,.18914,.21174,.23346,.25519,.27695,.29872,.32050)
WIDTH=1.76;Z0,Z1=1.04,2.20
CUT=.33
REVEAL="B095 南翼十五窗 · 深色窗衬"
GLASS="B095 南翼十五窗 · 深灰玻璃"
FRAME="B095 南翼十五窗 · 实体窗框"
GUARD="B095 南翼十五窗 · 防护铁栏"
NAMES={REVEAL,GLASS,FRAME,GUARD}
def mat(n,c,rough,metal=0):
 m=bpy.data.materials.get(n) or bpy.data.materials.new(n)
 m.diffuse_color=(*c,1);m.use_nodes=True
 s=m.node_tree.nodes.get("Principled BSDF");s.inputs["Base Color"].default_value=(*c,1);s.inputs["Roughness"].default_value=rough;s.inputs["Metallic"].default_value=metal
 return m
def kept_ids(a,o):
 return {v.index for v in o.data.vertices if coords(a,o,v)>a.w*CUT}
def check_mask(a,o,c):
 assert c.get("证据")==SOURCE and set(q.name for q in c.objects)==NAMES
 assert all(q.get(MARK)==True and q.type=="MESH" and not q.hide_render and not q.hide_viewport for q in c.objects)
 assert sig(o)==c[o.name+"原始签名"]
 mod=o.modifiers[MASK];assert mod.type=="MASK" and mod.show_viewport and mod.show_render and mod.vertex_group==MASK
 g=o.vertex_groups[MASK];ids={v.index for v in o.data.vertices if any(q.group==g.index and q.weight>.5 for q in v.groups)}
 assert ids==kept_ids(a,o)=={int(i) for i in c[o.name+"保留原点"]}
 for p in o.data.polygons:
  assert all(i in ids for i in p.vertices) or all(i not in ids for i in p.vertices)
 return ids
def apply(scene,data):
 a=footprint(data);root=next(o for o in scene.objects if o.get("档案编号")==CODE and o.get("地图ID")==KEY)
 assert not bpy.data.collections.get(GROUP)
 c=bpy.data.collections.new(GROUP);scene.collection.children.link(c);c["证据"]=SOURCE;c["范围"]="南翼十五窗与可见防护栏，非测绘；南端阴影内前五组只做清楚网格，北端后十组见外挑笼；未确认门阶不补"
 for n in OLDN:
  o=scene.objects[n];assert o.modifiers.get(NORTH_MASK) and o.modifiers.get(CENTER_MASK) and not o.modifiers.get(MASK)
  c[n+"原始签名"]=sig(o);ids=kept_ids(a,o);assert 0<len(ids)<len(o.data.vertices)
  for p in o.data.polygons:assert all(i in ids for i in p.vertices) or all(i not in ids for i in p.vertices)
  c[n+"保留原点"]=sorted(ids)
  g=o.vertex_groups.new(name=MASK);g.add(sorted(ids),1.0,"REPLACE");m=o.modifiers.new(MASK,"MASK");m.vertex_group=g.name
 ms={REVEAL:mat("南翼十五窗 · 暗槽",(.12,.14,.13),.8),GLASS:mat("南翼十五窗 · 青灰玻璃",(.20,.24,.23),.32,.16),FRAME:mat("南翼十五窗 · 灰金属窗框",(.47,.47,.42),.62,.22),GUARD:mat("南翼十五窗 · 深灰防护铁栏",(.36,.35,.30),.64,.33)}
 g=Batches(c)
 def box(n,u,d,z,dx,dy,dz):a.box(g,n,ms[n],u,d,z,dx,dy,dz)
 def rod(u,d,z,v,e,h,r=.015):a.tube(g,GUARD,ms[GUARD],(u,d,z),(v,e,h),r)
 for i,f in enumerate(FRACS):
  u=f*a.w
  box(REVEAL,u,-1.664,(Z0+Z1)/2,WIDTH+.10,.038,Z1-Z0+.12)
  box(GLASS,u,-1.635,(Z0+Z1)/2,WIDTH-.10,.032,Z1-Z0-.10)
  for x in (u-WIDTH/2,u,u+WIDTH/2):box(FRAME,x,-1.613,(Z0+Z1)/2,.052,.065,Z1-Z0+.045)
  for z in (Z0,Z1):box(FRAME,u,-1.613,z,WIDTH+.052,.065,.052)
  lo,hi=u-WIDTH*.54,u+WIDTH*.54;rear=-1.58;fore=-1.20 if i>=5 else -1.53
  zb=.73 if i>=5 else Z0-.05;zt=2.25
  for x in (lo,hi):
   rod(x,rear,zt,x,fore,zt,.023);rod(x,rear,zb,x,fore,zb,.023)
   rod(x,fore,zb,x,fore,zt,.023)
   if i>=5:
    rod(x,rear,zb,x,rear,zt,.020)
    for j in range(1,4):
     d=rear+(fore-rear)*j/4;rod(x,d,zb,x,d,zt,.012)
  for z in (zb,Z0,zt):rod(lo,fore,z,hi,fore,z,.023)
  for j in range(1,13):
   x=lo+(hi-lo)*j/13;rod(x,fore,zb,x,fore,zt,.012)
   if i>=5:rod(x,rear,zb,x,fore,zb,.012)
  if i>=5:
   for j in range(12):
    x=lo+(hi-lo)*j/12;nx=lo+(hi-lo)*(j+1)/12
    rod(x,fore+.003,1.46+(j%2)*.09,nx,fore+.003,1.46+((j+1)%2)*.09,.012)
 for o in g.flush():
  bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free()
  mx=o.matrix_world.copy();o.parent=root;o.matrix_parent_inverse=root.matrix_world.inverted();o.matrix_world=mx;o[MARK]=True
 bpy.context.view_layer.update();return check(scene,data)
def check(scene,data):
 a=footprint(data);c=bpy.data.collections[GROUP];root=next(o for o in scene.objects if o.get("档案编号")==CODE and o.get("地图ID")==KEY)
 dg=bpy.context.evaluated_depsgraph_get()
 for n in OLDN:
  o=scene.objects[n];ids=check_mask(a,o,c)
  for mname in (NORTH_MASK,CENTER_MASK):
   m=o.modifiers[mname];assert m.show_viewport and m.show_render
   vg=o.vertex_groups[m.vertex_group]
   ids=ids&{v.index for v in o.data.vertices if any(q.group==vg.index and q.weight>.5 for q in v.groups)}
  assert len(o.evaluated_get(dg).data.vertices)==len(ids)
  assert all(coords(a,o.evaluated_get(dg),v)>a.w*CUT for v in o.evaluated_get(dg).data.vertices)
 objs=list(c.objects);assert set(o.name for o in objs)==NAMES
 stair=scene.objects["台前侧向楼梯 · 实体梯级"]
 su=min(coords(a,stair,v) for v in stair.data.vertices)
 maxnew=0
 for o in objs:
  assert o.parent==root and o.get(MARK) and not o.hide_render and not o.hide_viewport
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold and e.is_contiguous for e in bm.edges) and bm.calc_volume(signed=True)>0;bm.free()
  u=[coords(a,o,v) for v in o.data.vertices];assert min(u)>0 and max(u)<a.w*CUT;maxnew=max(maxnew,max(u))
 assert maxnew<su-.03,(maxnew,su)
 n=0
 def ray(u,z,d,exp):
  nonlocal n
  h,_,_,_,o,_=scene.ray_cast(dg,a.p(u,d,z),-a.n,distance=1.6)
  assert h and o.name==exp,(u,z,d,exp,o.name if h else None);n+=1
 for i,f in enumerate(FRACS):
  u=f*a.w
  ray(u,1.04,-.90,GUARD)
  ray(u+.24,1.70,-1.60,GLASS)
  ray(u-WIDTH/2,1.68,-1.57,FRAME)
  if i>=5:ray(u-WIDTH*.54,.95,-.90,GUARD)
 for x,y in zip(FRACS[:-1],FRACS[1:]):ray((x+y)*a.w/2,1.70,-.95,WALL)
 return {"photo_registered_axes":len(FRACS),"observed_deep_guards":10,"conservative_shallow_guards":5,"new_editable_meshes":4,"real_facade_rays":n,"raw_old_meshes":4,"stair_clearance_m":round(su-maxnew,3)}
