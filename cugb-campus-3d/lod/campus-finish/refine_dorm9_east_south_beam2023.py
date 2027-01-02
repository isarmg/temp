"""B024 east short-face lower gray belt, confirmed by independent winter photos."""
import bpy,bmesh
from mathutils import Vector
from refine_dorm9_ne_lower084 import root_for,pt,bvh,make_geom,EU,EN,L,PARTS as OLD_NE_PARTS
from refine_dorm9_se_lower2025 import satellite_overlay
GROUP="B024 · 学9东南低层灰梁2023-25"
TAG="dorm9_east_south_beam2023"
NAME="学9东南 · 低层连续浅灰梁"
S0,S1=.423,8.917
D0,D1=-.008,.27
Z0,Z1=3.42,3.82
SRC1="https://hqjt.cugb.edu.cn/upload/resources/image/2024/02/20/240359.jpg"
SRC2="https://www.cugb.edu.cn/u/cms/www/202512/15213147qwgh.jpg"
SRC3="https://hqjt.cugb.edu.cn/c/2023-12-15/798257.shtml"
MAT="学9 · 浅灰框架梁柱"
def geom():
 return make_geom("east",[(S0,S1,D0,D1,Z0,Z1)])
def apply(scene):
 r=root_for(scene);assert bpy.data.collections.get(GROUP) is None
 c=bpy.data.collections.new(GROUP);scene.collection.children.link(c);c["依据"]=SRC1+" ; "+SRC2+" ; "+SRC3
 c["限制"]="仅东短面南段明证低层灰梁；相接北段原梁、柱模型标高估配，未补未定位窗、外机、楼牌。原楼、旧脚、柱不切不移。"
 v,f=geom();m=bpy.data.meshes.new(NAME);m.from_pydata(v,[],f);m.update();bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(m);bm.free();m.materials.append(bpy.data.materials[MAT])
 o=bpy.data.objects.new(NAME,m);c.objects.link(o);o.parent=r;o.matrix_parent_inverse=r.matrix_world.inverted();o[TAG]=True;o["依据"]=SRC1+" ; "+SRC2
 bpy.context.view_layer.update();return check(scene)
def check(scene):
 r=root_for(scene);c=bpy.data.collections[GROUP];o,=c.objects;assert o.name==NAME and o.get(TAG)and o.parent==r and o.visible_get()and not o.hide_render
 v,_=geom();assert len(o.data.vertices)==8 and all((o.matrix_world@p.co-q).length<.00008 for p,q in zip(o.data.vertices,v))
 bm=bmesh.new();bm.from_mesh(o.data)
 try:assert all(e.is_manifold for e in bm.edges)and bm.calc_volume(signed=True)>0
 finally:bm.free()
 t=bvh(o);rt=bvh(r)
 near=bpy.data.collections["B024 · 学9东北084 · 可见低部"]
 def match_ne(k):
  name,face,mat,boxes=OLD_NE_PARTS[k];vv,_=make_geom(face,boxes)
  x,=[x for x in near.objects if len(x.data.vertices)==len(vv)and all((x.matrix_world@a.co-b).length<.00008 for a,b in zip(x.data.vertices,vv))]
  return x
 oldbeam=match_ne(3)
 # Confirm same native physical z/d on the existing north half, not a blind
 # extrapolation of the photo's perspective. Keep old beam group untouched.
 ot=bvh(oldbeam);hits=joins=0
 for s in (.46,1.5,2.5,3.5,4.5,5.5,6.5,7.5,8.87):
  for z in (3.45,3.62,3.79):
   p=pt("east",s,.8,z);q=t.ray_cast(p,-EN,1.1)[0];a=rt.ray_cast(p,-EN,1.1)[0]
   assert q is not None and a is not None and abs((p-q).length-(.8-D1))<.002 and abs((p-a).length-.8)<.003
   hits+=1
 for s in (9.5,10.5,12.0,14.3):
  for z in (3.45,3.62,3.79):
   p=pt("east",s,.8,z);q=ot.ray_cast(p,-EN,1.1)[0]
   assert q is not None and abs((p-q).length-(.8-D1))<.002 and t.ray_cast(p,-EN,1.1)[0]is None
   joins+=1
 # Original SE and NE lower columns bound new beam with 3mm shadow joints.
 sec=bpy.data.collections["B024 · 学9东南 · 2025低石脚"]
 col,=[x for x in sec.objects if x.get("分件")==2]
 nc=match_ne(2)
 for s0,s1,colob in ((.30,S0,col),(9.05,S1,nc)):
  p=pt("east",s0,.8,3.62);assert bvh(colob).ray_cast(p,-EN,1.1)[0]is not None and t.ray_cast(p,-EN,1.1)[0]is None
 assert not t.overlap(bvh(col))and not t.overlap(bvh(nc))
 lo=[min(p[i]for p in v)for i in range(3)];hi=[max(p[i]for p in v)for i in range(3)];checks=contact=refs=0
 for old in scene.objects:
  if old==o or old.type!="MESH"or old.hide_render or old.hide_viewport:continue
  b=[old.matrix_world@Vector(q)for q in old.bound_box]
  if any(max(q[i]for q in b)<lo[i]-.0005 or min(q[i]for q in b)>hi[i]+.0005 for i in range(3)):continue
  if old.name=="S2B_50TMK_20260923_0_L2A":
   assert satellite_overlay(old);refs+=1;continue
  ov=t.overlap(bvh(old))
  if old==r:
   # Deliberate 8mm support key into the original unchanged wall.
   assert D0==-.008;contact+=len(ov);continue
  assert not ov,(old.name,len(ov));checks+=1
 assert contact>0
 return {"new_meshes":1,"length_m":round(S1-S0,3),"wall_and_new_rays":hits,"old_neighbor_beam_rays":joins,"old_column_joints":2,"ordinary_neighbor_checks":checks,"wall_support_pairs":contact,"reference_pairs":refs}
