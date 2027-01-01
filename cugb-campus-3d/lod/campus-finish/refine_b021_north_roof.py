"""Four aerial versions, conservative B021 north-inner roof rectangular relief.
Retains whole model geometry and existing three Boolean modifiers.
"""
import bpy,bmesh
from mathutils import Vector
from refine_b021_court_core import ROOT, sig, surface
from refine_b021_south_roof_fields import MOD as SOUTH_MOD, check_b021_south_roof_fields
COL='学17楼 B021 · 北翼内侧浅色屋面体'
MOD='B021北翼屋面 · 可逆名义浅收层'
MARK='B021北翼四期航片'
A=Vector((51.020,317.353,0));B=Vector((96.280,317.651,0));T=(B-A).normalized();N=Vector((T.y,-T.x,0));UP=Vector((0,0,1));TOP=49.99
# These conservative coordinates are not surveyed. Depth is nominal only.
TERR=(22.6,35.6,10.5,15.6,TOP-.45,TOP+.3)
BODY=(23.8,34.2,11.3,14.5,TOP-.462,TOP)
def p(u,v,z):return A+T*u+N*v+UP*z
def box(c,name,part,mat=None):
 u0,u1,v0,v1,z0,z1=part
 vv=[tuple(p(u,v,z)) for z in (z0,z1) for u,v in ((u0,v0),(u0,v1),(u1,v1),(u1,v0))]
 m=bpy.data.meshes.new(name);m.from_pydata(vv,[],((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)));m.update()
 if mat:m.materials.append(mat)
 o=bpy.data.objects.new(name,m);c.objects.link(o);o[MARK]=True;return o
def attach(root,cutter):
 m=root.modifiers.new(MOD,'BOOLEAN');m.operation='DIFFERENCE';m.solver='EXACT';m.object=cutter;return m
def apply_b021_north_roof(scene,parent,layers):
 root=scene.objects[ROOT];assert SOUTH_MOD in root.modifiers and MOD not in root.modifiers and not bpy.data.collections.get(COL)
 bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();old,vol=surface(root,dg)
 for u in (22.65,29.1,35.55):
  for v in (10.55,13.05,15.55):
   q,*_=old.ray_cast(p(u,v,TOP+1),-UP,2);assert q is not None and abs(q.z-TOP)<.005,(u,v,q)
 c=bpy.data.collections.new(COL);(parent or scene.collection).children.link(c)
 c['说明']='四期航片北翼内侧共同可辨浅色长方形核心：相对高差0.45m只是名义视觉表达；不认定用途或完整设备尺寸，不突破49.95m官方最高估配。'
 c['原根签名']=sig(root);c['原修改器']=list(m.name for m in root.modifiers);c['原评估体积']=vol
 cutter=box(c,'B021北翼 · 浅收层可逆刀体（不渲染）',TERR);cutter.display_type='WIRE';cutter.hide_render=True;cutter.hide_set(True);attach(root,cutter)
 ma=bpy.data.materials.new('B021北翼屋面 · 浅暖灰色');ma.diffuse_color=(.65,.64,.58,1);ma.use_nodes=True;ma.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=ma.diffuse_color
 box(c,'B021北翼 · 内侧浅色实见长方体',BODY,ma)
 bpy.context.view_layer.update();return check_b021_north_roof(scene,layers)
def oldcheck(scene,layers):
 root=scene.objects[ROOT];m=root.modifiers[MOD];cut=m.object;bodies=[o for o in bpy.data.collections[COL].objects if o!=cut]
 root.modifiers.remove(m)
 try:
  for o in bodies:o.hide_render=True;o.hide_set(True)
  bpy.context.view_layer.update()
  return check_b021_south_roof_fields(scene,layers)
 finally:
  attach(root,cut)
  for o in bodies:o.hide_render=False;o.hide_set(False)
  bpy.context.view_layer.update()
def check_b021_north_roof(scene,layers,check_old=True):
 root=scene.objects[ROOT];c=bpy.data.collections[COL];m=root.modifiers[MOD];cut=m.object;parts=[o for o in c.objects if o!=cut]
 assert len(parts)==1 and sig(root)==c['原根签名']
 body=parts[0]
 assert [q.name for q in root.modifiers if q!=m]==list(c['原修改器'])
 assert m.operation=='DIFFERENCE' and m.solver=='EXACT' and cut.hide_get() and cut.hide_render and not body.hide_get() and not body.hide_render
 for o in (cut,body):
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume()>0;bm.free()
 assert max(v.co.z for v in body.data.vertices)<=TOP+.001
 bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();tree,vol=surface(root,dg)
 u0,u1,v0,v1,z0,_=TERR;exp=(u1-u0)*(v1-v0)*(TOP-z0)
 assert abs(c['原评估体积']-vol-exp)<.1,(c['原评估体积'],vol,exp)
 body_rays=gap_rays=retained=0
 for i in range(13):
  for j in range(5):
   u=BODY[0]+.15+(BODY[1]-BODY[0]-.3)*i/12;v=BODY[2]+.15+(BODY[3]-BODY[2]-.3)*j/4
   ok,q,_,_,ob,_=scene.ray_cast(dg,p(u,v,TOP+.2),-UP,distance=1.0)
   assert ok and ob==body and abs(q.z-TOP)<.004,(u,v,q,ob.name if ob else None);body_rays+=1
 for u in (22.75,23.3,27,30,33,35.0,35.4):
  for v in (10.65,15.45):
   ok,q,_,_,ob,_=scene.ray_cast(dg,p(u,v,TOP+.2),-UP,distance=1.0)
   assert ok and ob==root and abs(q.z-z0)<.004,(u,v,q,ob.name if ob else None);gap_rays+=1
 for u,v in ((20,13),(37,13),(25,9),(32,9),(24,17),(33,17),(10,7),(8,16),(15,18),(10,24)):
  q,*_=tree.ray_cast(p(u,v,TOP+.2),-UP,1.0)
  assert q is not None and abs(q.z-TOP)<.004,(u,v,q);retained+=1
 old=oldcheck(scene,layers) if check_old else {}
 return dict(new_visible_meshes=1,hidden_reversible_cutter=1,nominal_peak=TOP,conservative_body_area_m2=round((BODY[1]-BODY[0])*(BODY[3]-BODY[2]),3),nominal_cut_volume_m3=round(exp,3),current_body_scene_rays=body_rays,current_recess_scene_rays=gap_rays,unchanged_roof_BVH_rays=retained,old_south_and_court_check=old)
