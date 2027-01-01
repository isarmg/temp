"""B010 east return northern upper strip, direct 2019 east oblique evidence.
A third isolated reversible mask only covers previous 52 unhandled eastern
source boxes; older southern and west masks and all other geometry remain.
"""
import bpy,bmesh,hashlib,struct
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from build_east_gate import Batches
from refine_research_east_upper import basis,components,check_coordinates,LEGACY,palette,B as START,Z0,Z1,RIB_D,MASK as SOUTH_MASK,masks_plan
from refine_research_west_street import MASK as WEST_MASK,west_basis,west_plan,check_research_west_street
from check_research_east_upper import faces,check_research_east_upper
COL="B010 · 科研楼 | 东返北段街景实证"
MARK="科研楼东返北段实景"
MASK="东返北段旧示意52盒可逆遮罩"
END=29.55
RIBS=(16.55,18.85,20.95,23.10)
AXIS,SW,SH=27.40,1.35,1.86
ROWS=(15.35,18.20,21.35,24.50,27.68,31.00,34.35,37.55)
SOURCE="百度成府路2019-02-08 09002200121902081309393817N 与 09002200121902081309404427N 两独立东北斜视；完整东上部。"
def selection(root,e):
 ans={}
 for o in root.children:
  if o.type!="MESH" or not o.name.startswith(LEGACY) or o.name[len(LEGACY):].split(".")[0] not in ("窗轴","竖向窗间","遮阳肋"):continue
  chosen=set()
  for island in components(o):
   us,ds,zs=zip(*(check_coordinates(e,o.matrix_world@o.data.vertices[i].co) for i in island))
   if min(ds)>-.075 and max(ds)<.445 and min(us)>START and min(zs)>12.80:
    assert max(us)<END;chosen.update(island)
  assert chosen and len(chosen)%8==0
  ans[o]=chosen
 assert len(ans)==4 and sum(len(v)//8 for v in ans.values())==52
 return ans
def rawsig(o):
 h=hashlib.sha256(str((o.name, o.parent.name if o.parent else None,tuple(tuple(r) for r in o.matrix_basis),tuple(tuple(r) for r in o.matrix_parent_inverse),tuple(m.name for m in o.data.materials))).encode())
 for v in o.data.vertices:h.update(struct.pack("<3f",*v.co))
 for f in o.data.polygons:h.update(struct.pack("<hh",len(f.vertices),f.material_index));h.update(struct.pack("<"+"i"*len(f.vertices),*f.vertices))
 return h.hexdigest()
def apply_research_east_northern(scene,parent,layers):
 bpy.context.view_layer.update();root,e=basis(scene,layers);plan=selection(root,e)
 assert COL not in bpy.data.collections and all(not o.modifiers.get(MASK) for o in plan)
 c=bpy.data.collections.new(COL);(parent or scene.collection).children.link(c)
 c["来源"]=SOURCE;c["范围"]="东面u16.282–29.55m、上部石墙、4可辨竖肋和8窗；原东南5肋5窗、西返、北墙、屋面、基座与园地不改。"
 c["尺寸性质"]="由同位角点及腰线归一化至原名义屋面标高，非精测。保留其余已验收面。"
 c["原四网格签名"]={o.name:rawsig(o) for o in plan}
 g=Batches(c);m=palette(scene);prefix="科研楼东返北段 · "
 def prism(label,key,u,v,z,Z,d,D):
  if min(v-u,Z-z,D-d)<.0005:return
  e.box(g,prefix+label,m[key],(u+v)/2,(d+D)/2,(z+Z)/2,v-u,D-d,Z-z)
 left,right=AXIS-SW/2,AXIS+SW/2
 prism("石肋后连续浅石墙","sand",START,left,Z0,Z1,-.027,.098)
 prism("靠北转角浅石墙","sand",right,END,Z0,Z1,-.023,.104)
 floor=Z0
 for z in ROWS:
  lo,hi=z-SH/2,z+SH/2
  prism("八窗之间浅石","sand",left,right,floor,lo,-.023,.104);floor=hi
  prism("北窄窗后退暗衬","slot",left+.025,right-.025,lo+.015,hi-.015,.006,.031)
  for a,b in ((left,left+.045),(right-.045,right)):prism("北窄窗两侧石返","trim",a,b,lo,hi,.020,.108)
  prism("北窄窗浅石窗台","sand",left-.034,right+.035,lo-.034,lo+.052,.015,.129)
  prism("北窄窗窄金属上沿","frame",left+.034,right-.033,hi-.048,hi-.017,.023,.066)
  prism("北窄窗窄金属竖框","frame",left+.074,left+.107,lo+.065,hi-.046,.026,.065)
 prism("八窗之间浅石","sand",left,right,floor,Z1,-.023,.104)
 for x,y in zip(RIBS,RIBS[1:]):
  mid=(x+y)/2;prism("竖肋之间退后暗槽","recess",mid-.330,mid+.330,Z0+.067,Z1-.047,.080,.111)
 for i,u in enumerate(RIBS,1):
  p=((.048,u-.252),(.261,u-.252),(RIB_D,u-.175),(RIB_D,u+.175),(.261,u+.252),(.048,u+.252))
  ring=[e.p(s,d,z) for z in (Z0+.020,Z1-.010) for d,s in p];n=len(p)
  f=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]
  f.extend((j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n))
  g.surf(prefix+f"石肋 {i}",m["sand"],ring,f)
 prism("连续上缘短收边","sand",START,END,Z1-.080,Z1,.078,.188)
 out=g.flush();inv=root.matrix_world.inverted()
 for o in out:
  w=o.matrix_world.copy();o.parent=root;o.matrix_parent_inverse=inv;o.matrix_world=w;o[MARK]=True;o["档案归属"]="B010"
 for o,chosen in plan.items():
  vg=o.vertex_groups.new(name=MASK);vg.add(sorted(chosen),1.,"REPLACE")
  md=o.modifiers.new(MASK,"MASK");md.vertex_group=vg.name;md.invert_vertex_group=True;md.use_smooth=False
 bpy.context.view_layer.update()
 return check_research_east_northern(scene,layers,check_old=False)
def check_research_east_northern_origin(scene,layers):
 """Current three-mask geometry vs. original faces; old two selections remain exact."""
 root,e=basis(scene,layers);plan=selection(root,e);c=bpy.data.collections[COL]
 _,we=west_basis(scene,layers);wplan=west_plan(root,we);splan=masks_plan(root,e)
 bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
 for o,new in plan.items():
  assert rawsig(o)==c["原四网格签名"][o.name]
  vg=o.vertex_groups[MASK];md=o.modifiers[MASK]
  assert md.type=="MASK" and md.invert_vertex_group and not md.use_smooth and md.show_viewport and md.show_render and md.vertex_group==vg.name
  gnew={v.index for v in o.data.vertices for p in v.groups if p.group==vg.index and p.weight>.8};assert gnew==new
  sout={i for group in splan[o] for i in group};west=wplan[o]
  assert not new&sout and not new&west and not sout&west
  for key,expected in ((SOUTH_MASK,sout),(WEST_MASK,west)):
   vg=o.vertex_groups[key];m=o.modifiers[key]
   assert m.show_viewport and m.show_render and m.invert_vertex_group and m.vertex_group==vg.name
   actual={v.index for v in o.data.vertices for p in v.groups if p.group==vg.index and p.weight>.8}
   assert actual==expected
  assert faces(o.evaluated_get(dg).data)==faces(o.data,sout|west|new)
 return root,e,plan
def check_research_east_northern_history(scene,layers):
 """Do not call historical masks checks directly on current three-MASK state."""
 root,e,plan=check_research_east_northern_origin(scene,layers);parts=list(bpy.data.collections[COL].objects)
 try:
  for o in plan:o.modifiers[MASK].show_viewport=False;o.modifiers[MASK].show_render=False
  for o in parts:o.hide_set(True);o.hide_render=True
  bpy.context.view_layer.update()
  return {"historical_south_east":check_research_east_upper(scene,layers),"historical_west":check_research_west_street(scene,layers)}
 finally:
  for o in parts:o.hide_set(False);o.hide_render=False
  for o in plan:o.modifiers[MASK].show_viewport=True;o.modifiers[MASK].show_render=True
  bpy.context.view_layer.update()
def check_research_east_northern(scene,layers,check_old=True):
 root,e,plan=check_research_east_northern_origin(scene,layers)
 if check_old:history=check_research_east_northern_history(scene,layers)
 parts=list(bpy.data.collections[COL].objects);assert all(o.type=="MESH" and o.parent==root and o.get(MARK) and o.visible_get() and not o.hide_render for o in parts)
 vv=[];ff=[];labels=[]
 for o in parts:
  bm=bmesh.new();bm.from_mesh(o.data);assert all(ed.is_manifold for ed in bm.edges) and abs(bm.calc_volume(signed=True))>0;bm.free()
  for v in o.data.vertices:
   u,d,z=check_coordinates(e,o.matrix_world@v.co);assert START-.0003<u<END+.0003 and -.028<d<RIB_D+.001 and Z0-.001<z<Z1+.001
  idx=len(vv);vv.extend(o.matrix_world@v.co for v in o.data.vertices)
  for p in o.data.polygons:ff.append(tuple(idx+j for j in p.vertices));labels.append(o.name)
 tree=BVHTree.FromPolygons(vv,ff);n=Vector((e.nx,e.ny,0));dg=bpy.context.evaluated_depsgraph_get();rays=actual=outside=0
 def hit(u,z,tag,depth,real=True):
  nonlocal rays,actual
  p=Vector(e.p(u,.75,z));q,nm,i,_=tree.ray_cast(p,-n,.77)
  assert i is not None and tag in labels[i] and abs(check_coordinates(e,q)[1]-depth)<.002,(u,z,tag,labels[i] if i is not None else None)
  assert nm.dot(n)>.65;rays+=1
  if real:
   ok,q,nm,_,o,_=scene.ray_cast(dg,p,-n,distance=.77);assert ok and o.get(MARK) and abs(check_coordinates(e,q)[1]-depth)<.002,(u,z,tag,o.name if ok else None)
   actual+=1
 for i,u in enumerate(RIBS,1):
  for z in (14.55,19.13,27.58,36.11,39.73):hit(u,z,f"石肋 {i}",RIB_D)
 for a,b in zip(RIBS,RIBS[1:]):
  for z in (15.3,27.5,39.0):hit((a+b)/2,z,"退后暗槽",.111)
 for z in ROWS:
  for u in (AXIS-.21,AXIS+.19):hit(u,z,"北窄窗后退暗衬",.031)
  hit(AXIS-SW/2+.021,z,"两侧石返",.108);hit(AXIS,z-SH/2+.019,"浅石窗台",.129)
 for u,z in ((24.3,19),(25.6,32),(29.1,20),(29.2,35)):hit(u,z,"浅石墙",.098 if u<AXIS else .104)
 for u,z in ((16.1,20),(14.68,35),(29.8,25),(18,12.5),(27,9),(20,41.0)):
  q,*_=tree.ray_cast(Vector(e.p(u,.75,z)),-n,.77);assert q is None;outside+=1
 result={"editable_meshes":len(parts),"modeled_upper_m":round(END-START,3),"visible_ribs":4,"visible_north_window_rows":8,"preserved_raw_meshes":4,"masked_old_east_northern_boxes":52,"masked_original_faces":312,"new_BVH_probes":rays,"new_actual_scene_probes":actual,"out_of_scope_probes":outside}
 if check_old:result["historical_rollback_checks"]=history
 return result
