"""North-east wing only: photo shows four levels, not old estimated five.
Keep all original raw topology and horizontal bay assumptions; reversible masks.
"""
import bpy,bmesh
from mathutils import Vector
from refine_dorm10_north_blank114 import A,B,U,N,Z,OLD,MASK as OLD_MASK,components,root_for,pt,bvh_from
GROUP="B015 · 学10东北北墙114 · 四层重新配准"
TAG="学10东北四层114"
MASK="学10东北114四层 · 可恢复原估配遮罩"
L=(B-A).length
SOURCE=(2.08,4.97,7.86,10.75,13.64)
TARGET={0:2.25,1:5.76,2:9.27,4:12.77}
BEAMS=(3.73,7.24,10.75)
P1="https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820833/imgs/mobile_f.jpg"
P2="https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820832/imgs/mobile_r.jpg"
def spec(scene):
 root_for(scene);out={}
 for o in bpy.data.collections[OLD].all_objects:
  beam=o.name=="浅灰腰线 · 层梁"
  win=o.name.startswith(("红砖框格内灰窗","北面窗侧可见外机")) and not o.name.endswith(".001")
  if not(beam or win):continue
  oldset=set()
  if o.vertex_groups.get(OLD_MASK):
   vi=o.vertex_groups[OLD_MASK].index;oldset={v.index for v in o.data.vertices if any(g.group==vi and g.weight>.5 for g in v.groups)}
  pts=[o.matrix_world@v.co-A for v in o.data.vertices];sel=set();moves={};pieces=0
  for co in components(o):
   p=[pts[i] for i in co];ss=[v.dot(U)for v in p];dd=[v.dot(N)for v in p];zz=[v.z for v in p];zc=(max(zz)+min(zz))/2
   if min(ss)<-.005 or max(ss)>L+.005 or min(dd)<.01 or max(dd)>.8:continue
   if beam:
    if zc>14.:continue
   elif min(ss)<3.67 or not any(abs(zc-v)<1.05 for v in SOURCE):
    continue
   assert not oldset.intersection(co),(o.name,min(ss),max(ss))
   sel.update(co);pieces+=1
   if beam:
    for i in co:moves[i]=None
   else:
    row=min(range(5),key=lambda k:abs(zc-SOURCE[k]))
    for i in co:moves[i]=None if row not in TARGET else TARGET[row]-SOURCE[row]
  if sel:
   faces={p.index for p in o.data.polygons if all(i in sel for i in p.vertices)}
   assert len(faces)>0 and all(not any(i in sel for i in p.vertices) or p.index in faces for p in o.data.polygons)
   out[o.name]=(sel,faces,moves,pieces)
 assert len(out)==13,(len(out),list(out))
 return out
def build(scene,name,coords,faces,mat,group):
 label=f"B015 N4 · {len(group.objects)+1:02d}"
 me=bpy.data.meshes.new(label);me.from_pydata(coords,[],faces);me.update()
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free();me.update()
 o=bpy.data.objects.new(label,me);group.objects.link(o);o[TAG]=True;o["原对象"]=name;o["证据"]=P1+" ; "+P2
 me.materials.append(mat);return o
def replacements(scene,name,data,group=None):
 o=scene.objects[name];sel,faces,moves,pieces=data
 verts=[];polys=[];idx={}
 if name=="浅灰腰线 · 层梁":
  for z in BEAMS:
   k=len(verts);z0=z-.17;z1=z+.17
   verts.extend(pt(s,d,zz) for s,d,zz in ((0,.029,z0),(L,.029,z0),(L,.319,z0),(0,.319,z0),(0,.029,z1),(L,.029,z1),(L,.319,z1),(0,.319,z1)))
   polys.extend(tuple(k+i for i in q)for q in ((0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)))
 else:
  for i in sorted(sel):
   if moves[i] is None:continue
   idx[i]=len(verts);verts.append(o.matrix_world@o.data.vertices[i].co+Z*moves[i])
  for f in o.data.polygons:
   if f.index in faces and all(i in idx for i in f.vertices):polys.append(tuple(idx[i]for i in f.vertices))
 if group and verts:
  child=build(scene,name,verts,polys,o.data.materials[0],group)
  child["保留原横向估配"]=True
 return verts,polys
def apply(scene):
 assert not bpy.data.collections.get(GROUP)
 group=bpy.data.collections.new(GROUP);scene.collection.children.link(group)
 group["证据"]=P1+" ; "+P2
 group["限制"]="明确北东翼四层、三层间灰带；仅校正纵向，既有未测绘横向窗位与外机为原估配，未从遮挡处新增推定窗。保留原第一空跨楼牌及原中段。"
 data=spec(scene)
 for name,(sel,faces,moves,pieces) in data.items():
  o=scene.objects[name];assert not o.vertex_groups.get(MASK) and not o.modifiers.get(MASK)
  vg=o.vertex_groups.new(name=MASK);vg.add(sorted(sel),1,"REPLACE")
  mod=o.modifiers.new(MASK,"MASK");mod.vertex_group=vg.name;mod.invert_vertex_group=True
  replacements(scene,name,(sel,faces,moves,pieces),group)
 bpy.context.view_layer.update();return check(scene)
def face_sig(mesh,p):
 return (tuple(sorted(tuple(round(x,5)for x in mesh.vertices[i].co)for i in p.vertices)),p.material_index)
def check(scene):
 group=bpy.data.collections[GROUP];data=spec(scene);dg=bpy.context.evaluated_depsgraph_get();masked=remain=restored=pieces=0
 for name,(sel,faces,moves,n) in data.items():
  o=scene.objects[name];vg=o.vertex_groups[MASK];mod=o.modifiers[MASK];assert mod.type=="MASK" and mod.invert_vertex_group and mod.show_viewport and mod.show_render and mod.vertex_group==vg.name
  assert {v.index for v in o.data.vertices if any(g.group==vg.index and g.weight>.5 for g in v.groups)}==sel
  combined=set(sel);old=o.vertex_groups.get(OLD_MASK)
  if old:combined|={v.index for v in o.data.vertices if any(g.group==old.index and g.weight>.5 for g in v.groups)}
  expected=sorted(face_sig(o.data,p)for p in o.data.polygons if not any(i in combined for i in p.vertices))
  ev=o.evaluated_get(dg).data;assert sorted(face_sig(ev,p)for p in ev.polygons)==expected,name
  masked+=len(faces);remain+=len(expected);pieces+=n
  vv,ff=replacements(scene,name,(sel,faces,moves,n));new=next((x for x in group.objects if x.get("原对象")==name),None)
  if not vv:assert new is None;continue
  assert new and len(new.data.vertices)==len(vv) and len(new.data.polygons)==len(ff)
  assert all((new.matrix_world@v.co-p).length<.0001 for v,p in zip(new.data.vertices,vv))
  bm=bmesh.new();bm.from_mesh(new.data)
  try:assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0
  finally:bm.free()
  restored+=len(new.data.polygons)
 gt=bvh_from(next(x for x in group.objects if x.get("原对象")=="红砖框格内灰窗 · 玻璃"))
 oldgt=bvh_from(scene.objects["红砖框格内灰窗 · 玻璃"],True)
 bt=bvh_from(next(x for x in group.objects if x.get("原对象")=="浅灰腰线 · 层梁"))
 oldbt=bvh_from(scene.objects["浅灰腰线 · 层梁"],True)
 rays=0
 for s in (5.35,8.68,12.01,15.34,18.67,22.,25.33,28.66):
  for z in TARGET.values():
   q=gt.ray_cast(pt(s,.8,z),-N,1)[0];assert q is not None and abs((q-A).dot(N)-.201)<.003,(s,z,q)
   assert oldgt.ray_cast(pt(s,.8,z),-N,1)[0] is None;rays+=2
  for z in BEAMS:
   q=bt.ray_cast(pt(s,.8,z),-N,1)[0];assert q is not None and abs((q-A).dot(N)-.319)<.003;rays+=1
  for z in (3.08,5.97,8.86,11.75):
   assert oldbt.ray_cast(pt(s,.8,z),-N,1)[0] is None;rays+=1
 for z in TARGET.values():
  assert gt.ray_cast(pt(2.0,.8,z),-N,1)[0] is None;rays+=1
 assert len(group.objects)>=8
 return {"wall_length_m":round(L,3),"levels":4,"interfloor_beams":3,"new_meshes":len(group.objects),"masked_original_objects":len(data),"masked_components":pieces,"masked_faces":masked,"unchanged_eval_faces":remain,"new_faces":restored,"physical_rays":rays,"horizontal_bays_legacy_estimate":True}
