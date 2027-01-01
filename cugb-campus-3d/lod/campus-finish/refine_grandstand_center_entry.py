"""Actual double doorway and four windows below B095 center podium."""
import bpy,bmesh
from refine_grandstand import CODE,KEY
from refine_grandstand_north_stair import footprint
from refine_grandstand_north_front_cages import OLDN, MASK as NORTH_MASK,sig,coords,WALL
from build_east_gate import Batches
GROUP="B095 · 中央台基实景双扇门与四窗"
MASK="B095 中央真实门窗遮罩"
SRC="https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/69066373/imgs/mobile_b.jpg ; https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/69066374/imgs/mobile_l.jpg ; https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/69066372/imgs/mobile_f.jpg"
DOOR="B095 中央台基 · 灰色双扇门"
FRAME="B095 中央台基 · 门框与门扇压线"
HANDLES="B095 中央台基 · 两个门拉手"
REVEAL="B095 中央台基 · 窗洞暗衬"
GLASS="B095 中央台基 · 四窗灰玻璃"
WINFRAME="B095 中央台基 · 四窗铝框"
BARS="B095 中央台基 · 贴墙防护栏"
# Two independent opposing panoramas show two windows each side of central entry.
X=(-10.75,-4.42,4.42,10.75)
Z0,Z1=1.14,2.31
def material(n,c,r=.65,m=0):
 mat=bpy.data.materials.get(n) or bpy.data.materials.new(n);mat.diffuse_color=(*c,1);mat.use_nodes=True
 s=mat.node_tree.nodes.get("Principled BSDF");s.inputs["Base Color"].default_value=(*c,1);s.inputs["Roughness"].default_value=r;s.inputs["Metallic"].default_value=m;return mat
def apply(scene,parent,data):
 a=footprint(data);c=a.w/2;root=next(o for o in scene.objects if o.get("档案编号")==CODE and o.get("地图ID")==KEY)
 assert not bpy.data.collections.get(GROUP)
 group=bpy.data.collections.new(GROUP);parent.children.link(group);group["证据"]=SRC
 for n in OLDN:
  o=scene.objects[n];assert o.modifiers.get(NORTH_MASK)
  group[n+"旧网格签名"]=sig(o)
  ids=[v.index for v in o.data.vertices if abs(coords(a,o,v)-c)>13.5]
  assert 0<len(ids)<len(o.data.vertices)
  vg=o.vertex_groups.new(name=MASK);vg.add(ids,1.0,"REPLACE")
  md=o.modifiers.new(MASK,"MASK");md.vertex_group=vg.name
  group[n+"保留原点"]=len(ids)
 g=Batches(group)
 dark=material("看台中央暗窗衬",(.14,.16,.14))
 glass=material("看台中央窗灰玻璃",(.20,.24,.23),.32,.1)
 gray=material("看台中央门扇灰绿",(.37,.41,.37),.7)
 trim=material("看台中央门边压线",(.44,.47,.43),.65,.1)
 metal=material("看台中央防护铁条",(.37,.38,.33),.62,.35)
 def box(n,m,x,d,z,w,depth,h):a.box(g,n,m,c+x,d,z,w,depth,h)
 # Door bottom at the existing front plinth; double leaf closed for display.
 for x in (-.65,.65):
  box(DOOR,gray,x,-1.624,1.56,1.28,.075,1.99)
  for z,hh in ((1.21,.60),(2.03,.76)):
   for side in (-1,1):box(FRAME,trim,x+side*.48,-1.578,z,.045,.025,hh)
   for side in (-1,1):box(FRAME,trim,x,-1.578,z+side*hh/2,.96,.025,.045)
 for x in (-1.32,0,1.32):box(FRAME,trim,x,-1.575,1.56,.077,.11,2.08)
 box(FRAME,trim,0,-1.575,2.59,2.72,.11,.085)
 for x in (-.13,.13):box(HANDLES,metal,x,-1.486,1.59,.045,.036,.34)
 for i,x in enumerate(X):
  w=1.72 if i in (1,2) else 1.46
  box(REVEAL,dark,x,-1.665,(Z0+Z1)/2,w+.10,.038,Z1-Z0+.08)
  box(GLASS,glass,x,-1.631,(Z0+Z1)/2,w-.10,.025,Z1-Z0-.10)
  for d in (-w/2,w/2):box(WINFRAME,trim,x+d,-1.606,(Z0+Z1)/2,.048,.043,Z1-Z0)
  for z in (Z0,Z1):box(WINFRAME,trim,x,-1.606,z,w+.04,.043,.048)
  for j in range(1,10):
   u=x-w/2+j*w/10;box(BARS,metal,u,-1.55,(Z0+Z1)/2,.025,.036,Z1-Z0)
  for z in (Z0+.13,Z1-.12):box(BARS,metal,x,-1.55,z,w,.036,.027)
 for o in g.flush():
  bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free()
  mx=o.matrix_world.copy();o.parent=root;o.matrix_parent_inverse=root.matrix_world.inverted();o.matrix_world=mx
 bpy.context.view_layer.update()
 return check(scene,data)
def check(scene,data):
 a=footprint(data);c=a.w/2;group=bpy.data.collections[GROUP];obs={o.name:o for o in group.objects}
 assert set(obs)=={DOOR,FRAME,HANDLES,REVEAL,GLASS,WINFRAME,BARS}
 graph=bpy.context.evaluated_depsgraph_get()
 for n,cut in zip(OLDN,(40,40,360,80)):
  o=scene.objects[n];assert group[n+"旧网格签名"]==sig(o)
  assert o.modifiers[NORTH_MASK].show_viewport and o.modifiers[MASK].show_viewport and o.modifiers[MASK].show_render
  assert len(o.data.vertices)-group[n+"保留原点"]==cut
  ev=o.evaluated_get(graph)
  assert all(abs(coords(a,ev,v)-c)>13.5 for v in ev.data.vertices)
 for o in obs.values():
  bm=bmesh.new();bm.from_mesh(o.data)
  assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0;bm.free()
  assert all(abs(coords(a,o,v)-c)<13.5 for v in o.data.vertices)
 def ray(x,z,d,n):
  h,l,_,_,o,_=scene.ray_cast(graph,a.p(c+x,d,z),-a.n,distance=1.2)
  assert h and o.name==n,(x,z,d,n,o.name if h else None)
 k=0
 for x in (-.65,.65):
  ray(x,1.24,-1.42,DOOR);ray(x,2.59,-1.42,FRAME);k+=2
 for x in (-.13,.13):ray(x,1.59,-1.40,HANDLES);k+=1
 for i,x in enumerate(X):
  w=1.72 if i in (1,2) else 1.46
  ray(x+.07,1.71,-1.59,GLASS);ray(x,1.72,-1.42,BARS);ray(x-w/2,1.72,-1.57,WINFRAME);k+=3
 for x in (-7.5,7.5,-2.7,2.7):ray(x,1.72,-1.42,WALL);k+=1
 return {"door_leaves":2,"observed_windows":4,"editable_meshes":len(obs),"real_rays":k,"old_original_meshes_preserved":4}
