"""B095: register eight visible north-end front window guards to facade anchors."""
import bpy,bmesh,hashlib
from mathutils import Vector
from refine_grandstand import CODE,KEY,GROUP as OLD
from refine_grandstand_north_stair import footprint
from build_east_gate import Batches
GROUP="B095 · 东正面北端八窗与外挑护栏"
SOURCE="https://www.cugb.edu.cn/u/cms/www/202304/21203608nt0w.jpg ; https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/69066372/imgs/mobile_r.jpg ; https://www.cugb.edu.cn/u/cms/www/202611/01143452m4f7.jpg"
MASK="B095 北端八窗实景可逆遮罩"
OLDN=("台下已见类型 · 模拟窗洞","台下窗玻璃","可见铁栏窗棂","可见铁栏横棂")
WALL="台下浅米灰连续墙面"
FRAME="B095 北端八窗 · 实体窗套"
GLASS="B095 北端八窗 · 深灰玻璃"
GUARD="B095 北端八窗 · 外挑铁栏笼"
REVEAL="B095 北端八窗 · 深色衬口"
# Landmark-anchored facade fractions, north endpoint at u=w. Not surveyed.
FRACS=(.837,.858,.879,.900,.921,.942,.963,.984)
WIDTH=1.76
Z0=1.04
Z1=2.20
CUT=0.817
def nameobj(n):return bpy.data.objects[n]
def sig(o):
 h=hashlib.sha256()
 h.update(str(tuple(round(x,6) for row in o.matrix_world for x in row)).encode())
 for v in o.data.vertices:h.update(str(tuple(round(x,6) for x in v.co)).encode())
 for p in o.data.polygons:h.update(str((tuple(p.vertices),p.material_index)).encode())
 return h.hexdigest()
def coords(a,o,v):return (o.matrix_world@v.co-a.a).dot(a.v)
def mats():
 def m(n,c,rough,metal=0):
  m=bpy.data.materials.get(n) or bpy.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True
  s=m.node_tree.nodes.get("Principled BSDF");s.inputs["Base Color"].default_value=(*c,1);s.inputs["Roughness"].default_value=rough;s.inputs["Metallic"].default_value=metal;return m
 return dict(reveal=m("看台北八窗暗口",(.12,.14,.13),.8),glass=m("看台北八窗旧灰玻璃",(.20,.24,.23),.32,.16),frame=m("看台北八窗旧金属框",(.47,.47,.42),.62,.22),guard=m("看台北八窗防护铁栏",(.42,.40,.33),.64,.33))
def apply(scene,parent,data):
 a=footprint(data);root=next(o for o in scene.objects if o.get("档案编号")==CODE and o.get("地图ID")==KEY)
 assert not bpy.data.collections.get(GROUP)
 grp=bpy.data.collections.new(GROUP);parent.children.link(grp);grp["照片证据"]=SOURCE
 for n in OLDN:
  o=nameobj(n); grp[n+"原始签名"]=sig(o)
  assert o.modifiers.get(MASK) is None
  ids=[v.index for v in o.data.vertices if coords(a,o,v)<a.w*CUT]
  assert 0<len(ids)<len(o.data.vertices)
  vg=o.vertex_groups.new(name=MASK);vg.add(ids,1.0,"REPLACE")
  mod=o.modifiers.new(MASK,"MASK");mod.vertex_group=vg.name
  grp[n+"保留点"]=len(ids)
 ms=mats();g=Batches(grp)
 def box(n,k,u,d,z,dx,dy,dz):a.box(g,n,ms[k],u,d,z,dx,dy,dz)
 def rod(u,d,z,v,e,h,r=.016):a.tube(g,GUARD,ms["guard"],(u,d,z),(v,e,h),r)
 for f in FRACS:
  u=f*a.w
  box(REVEAL,"reveal",u,-1.664,(Z0+Z1)/2,WIDTH+.10,.038,Z1-Z0+.12)
  box(GLASS,"glass",u,-1.635,(Z0+Z1)/2,WIDTH-.10,.032,Z1-Z0-.10)
  for x in (u-WIDTH/2,u,u+WIDTH/2):box(FRAME,"frame",x,-1.613,(Z0+Z1)/2,.052,.065,Z1-Z0+.045)
  for z in (Z0,Z1):box(FRAME,"frame",u,-1.613,z,WIDTH+.052,.065,.052)
  # Slender external protective cage, with a projecting lower basket and front rods.
  lo=u-WIDTH*.54; hi=u+WIDTH*.54; rear=-1.58; fore=-1.20; zb=.73;zt=2.25
  for x in (lo,hi):
   rod(x,rear,zt,x,fore,zt,.023);rod(x,rear,zb,x,fore,zb,.023)
   rod(x,fore,zb,x,fore,zt,.023);rod(x,rear,zb,x,rear,zt,.020)
   for j in range(1,4):
    d=rear+(fore-rear)*j/4;rod(x,d,zb,x,d,zt,.012)
  for z in (zb,1.04,zt):rod(lo,fore,z,hi,fore,z,.023)
  for j in range(1,13):
   x=lo+(hi-lo)*j/13
   rod(x,fore,zb,x,fore,zt,.012)
   rod(x,rear,zb,x,fore,zb,.012)
  # The curved zig-zag band is visibly present across the fixed front rail.
  for j in range(12):
   x=lo+(hi-lo)*j/12; nx=lo+(hi-lo)*(j+1)/12
   rod(x,fore+.003,1.46+(j%2)*.09,nx,fore+.003,1.46+((j+1)%2)*.09,.012)
 for o in g.flush():
  bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free()
  mx=o.matrix_world.copy();o.parent=root;o.matrix_parent_inverse=root.matrix_world.inverted();o.matrix_world=mx
 bpy.context.view_layer.update()
 return check(scene,data)
def check(scene,data):
 a=footprint(data);grp=bpy.data.collections[GROUP]; objs={o.name:o for o in grp.objects}
 assert set(objs)=={REVEAL,GLASS,FRAME,GUARD}
 for n,removed in zip(OLDN,(40,40,360,80)):
  o=nameobj(n);assert sig(o)==grp[n+"原始签名"]
  assert len(o.data.vertices)-grp[n+"保留点"]==removed,(n,len(o.data.vertices)-grp[n+"保留点"],removed)
  mod=o.modifiers[MASK];assert mod.show_viewport and mod.show_render
  ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
  primary=o.vertex_groups[MASK]
  kept={v.index for v in o.data.vertices if any(g.group==primary.index and g.weight>.5 for g in v.groups)}
  assert kept=={v.index for v in o.data.vertices if coords(a,o,v)<a.w*CUT}
  assert len(kept)==grp[n+"保留点"]
  central=o.modifiers.get("B095 中央真实门窗遮罩")
  expected=kept
  if central and central.show_viewport:
   secondary=o.vertex_groups[central.vertex_group]
   keep2={v.index for v in o.data.vertices if any(g.group==secondary.index and g.weight>.5 for g in v.groups)}
   assert keep2=={v.index for v in o.data.vertices if abs(coords(a,o,v)-a.w/2)>13.5}
   expected=expected&keep2
  # The separately photographed south windows add a third precise, reversible
  # MASK to these same four original meshes. Authenticate the new collection,
  # old raw signature, type, exact vertex membership and complete components.
  # Neither the historical north/central mask tests nor physical rays change.
  from refine_grandstand_south_front_cages import GROUP as SOUTH_GROUP,MASK as SOUTH_MASK,check_mask as check_south_mask
  south_group=bpy.data.collections.get(SOUTH_GROUP)
  if south_group:
   assert south_group.name in scene.collection.children and central and central.show_viewport and central.show_render
   expected=expected&check_south_mask(a,o,south_group)
  else:
   assert not o.modifiers.get(SOUTH_MASK)
  assert len(ev.data.vertices)==len(expected)
  assert all(coords(a,ev,v)<a.w*CUT for v in ev.data.vertices)
 for o in objs.values():
  bm=bmesh.new();bm.from_mesh(o.data)
  assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0
  bm.free()
  assert all(a.w*CUT<(o.matrix_world@v.co-a.a).dot(a.v)<a.w for v in o.data.vertices)
 graph=bpy.context.evaluated_depsgraph_get()
 n=0
 def ray(u,z,d,exp):
  nonlocal n
  h,loc,_,_,o,_=scene.ray_cast(graph,a.p(u,d,z),-a.n,distance=1.6)
  assert h and o.name==exp,(u,z,d,exp,o.name if h else None);n+=1
 for f in FRACS:
  u=f*a.w
  ray(u-WIDTH*.54,.95,-.90,GUARD)
  ray(u,1.04,-.90,GUARD)
  # behind projecting cage, glass remains present
  ray(u+.24,1.70,-1.60,GLASS)
  ray(u-WIDTH/2,1.68,-1.55,FRAME)
 for x,y in zip(FRACS[:-1],FRACS[1:]):ray((x+y)*a.w/2,1.70,-.95,WALL)
 return {"replaced_generic_north_window_axes":5,"photo_registered_axes":8,"new_editable_meshes":len(objs),"real_facade_rays":n,"original_mesh_signatures_unchanged":4}
