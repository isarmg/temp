"""B021 south roof pale four blocks and blue-gray band; four aerial views.
Nominal shallow local depth, absolute peak unchanged. No inferred equipment/function.
"""
import bpy,bmesh,math
from mathutils import Vector
from refine_b021_court_core import ROOT, MOD as COURT_MOD, sig, surface, check_b021_court_core
COL='学17楼 B021 · 南翼四浅色屋面凸块与蓝灰条片'
MOD='B021南翼屋面 · 可逆名义浅收层'
MARK='B021南翼四期屋面形态'
A=Vector((62.938,264.197,0));B=Vector((110.248,264.480,0));T=(B-A).normalized();N=Vector((-T.y,T.x,0));UP=Vector((0,0,1));TOP=49.99
# u eastward from southwest main south wing, v inward from upper south edge.
U=(5.25,10.1,14.85,19.0);W=(3.0,3.05,3.0,2.75);V=3.9;D=2.6
# shallow terrace limited to group. Blue strip intersects all four nominal projection envelopes.
TERR=(2.9,21.0,1.8,6.0,TOP-.60,TOP+.25)
FIELD=(12.0,26.4,10.3,16.7,TOP-.13,TOP+.25)
def p(u,v,z):return A+u*T+v*N+z*UP
def boxes(c,name,parts,material=None):
 vv=[];ff=[]
 for u0,u1,v0,v1,z0,z1 in parts:
  k=len(vv);vv.extend(tuple(p(u,v,z)) for z in (z0,z1) for u,v in ((u0,v0),(u1,v0),(u1,v1),(u0,v1)))
  ff.extend(tuple(k+i for i in a) for a in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)))
 m=bpy.data.meshes.new(name);m.from_pydata(vv,[],ff);m.update()
 if material:m.materials.append(material)
 o=bpy.data.objects.new(name,m);c.objects.link(o);o[MARK]=True;return o
def material(name,color):
 m=bpy.data.materials.new('B021南翼屋面 · '+name);m.diffuse_color=(*color,1);m.use_nodes=True
 m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*color,1);return m
def attach(root,o):
 cut=root.modifiers.new(MOD,'BOOLEAN');cut.operation='DIFFERENCE';cut.solver='EXACT';cut.object=o;return cut
def apply_b021_south_roof_fields(scene,parent,layers):
 root=scene.objects[ROOT];assert COURT_MOD in root.modifiers and MOD not in root.modifiers and COL not in bpy.data.collections
 bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();base,vol=surface(root,dg)
 for u0,u1,v0,v1,z0,z1 in (TERR,FIELD):
  for u in (u0+.05,(u0+u1)/2,u1-.05):
   for v in (v0+.05,(v0+v1)/2,v1-.05):
    q,_,_,_=base.ray_cast(p(u,v,TOP+1),-UP,2);assert q and abs(q.z-TOP)<.005,(u,v,q)
 c=bpy.data.collections.new(COL);(parent or scene.collection).children.link(c)
 c['关联楼体']='B021 / w299166889';c['范围']='四期航影共同可见南翼四块浅色长方及蓝灰条片；名义浅层深度仅用于可见几何，未知实际设备、用途或精确高度；不突破官方最高估配。'
 c['屋面前体积']=vol;c['原根签名']=sig(root);c['原修改器']=list(m.name for m in root.modifiers)
 cutter=boxes(c,'B021南翼 · 两个浅层可逆刀体（不渲染）',[TERR,FIELD]);cutter.display_type='WIRE';cutter.hide_render=True;cutter.hide_set(True);attach(root,cutter)
 pale=material('浅白矩形',(.70,.72,.68));dark=material('蓝灰条片',(.19,.27,.31));light=material('蓝灰条片浅差',(.25,.32,.36))
 for i,(u,w) in enumerate(zip(U,W),1):
  boxes(c,'B021南翼 · 浅白实见长方体'+str(i),[(u-w/2,u+w/2,V-D/2,V+D/2,TERR[4]-.012,TOP)],pale)
 u0,u1,v0,v1,*_=FIELD;span=(u1-u0)/6
 for i in range(6):
  boxes(c,'B021南翼 · 蓝灰实见条片'+str(i+1),[(u0+i*span+.04,u0+(i+1)*span-.04,v0+.03,v1-.03,FIELD[4]-.01,TOP-.008)],dark if i%2 else light)
 bpy.context.view_layer.update();return check_b021_south_roof_fields(scene,layers)
def oldcheck(scene,layers):
 root=scene.objects[ROOT];c=bpy.data.collections[COL];m=root.modifiers[MOD];old=m.object
 parts=[o for o in c.objects if o!=old]
 root.modifiers.remove(m)
 try:
  for o in parts:o.hide_render=True;o.hide_set(True)
  bpy.context.view_layer.update();return check_b021_court_core(scene,layers)
 finally:
  attach(root,old)
  for o in parts:o.hide_render=False;o.hide_set(False)
  bpy.context.view_layer.update()
def check_b021_south_roof_fields(scene,layers,check_old=True):
 root=scene.objects[ROOT];c=bpy.data.collections[COL];cut=root.modifiers[MOD];cutter=cut.object
 assert [m.name for m in root.modifiers if m!=cut]==list(c['原修改器']) and sig(root)==c['原根签名']
 assert cut.operation=='DIFFERENCE' and cut.solver=='EXACT' and cutter.hide_get() and cutter.hide_render
 parts=[o for o in c.objects if o!=cutter];assert len(parts)==10
 for o in c.objects:
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume()>0;bm.free()
  if o!=cutter:assert max(v.co.z for v in o.data.vertices)<=TOP+.001 and not o.hide_get() and not o.hide_render
 bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();tree,vol=surface(root,dg)
 exp=sum((u1-u0)*(v1-v0)*(TOP-z0) for u0,u1,v0,v1,z0,z1 in (TERR,FIELD));assert abs(c['屋面前体积']-vol-exp)<.8
 count=0;gap=0;ret=0
 for i,(u,w) in enumerate(zip(U,W),1):
  for fx in (-.7,0,.7):
   for fy in (-.7,0,.7):
    pos=p(u+fx*w/2,V+fy*D/2,TOP+.30);ok,q,_,_,o,_=scene.ray_cast(dg,pos,-UP,distance=1.2)
    assert ok and o.name.endswith('长方体'+str(i)) and abs(q.z-TOP)<.002,(i,q,o.name if o else None);count+=1
 for j in range(6):
  us=FIELD[0]+(j+.5)*(FIELD[1]-FIELD[0])/6
  for v in (11,13.5,16):
   ok,q,_,_,o,_=scene.ray_cast(dg,p(us,v,TOP+.30),-UP,distance=.8)
   assert ok and o.name.endswith('条片'+str(j+1)) and abs(q.z-TOP+.008)<.002;count+=1
 for u in (3.05,7.7,12.4,16.7,20.85):
  for v in (2.0,5.75):
   ok,q,_,_,o,_=scene.ray_cast(dg,p(u,v,TOP+.30),-UP,distance=1.2)
   assert ok and o==root and abs(q.z-TERR[4])<.003,(u,v,q,o.name if o else None);gap+=1
 # Core and all around local work still same evaluated roof level as old.
 for u,v in ((1.5,2),(22,4),(9,8),(27.5,14),(10.5,14),(17,18),(35,10)):
  q,*_=tree.ray_cast(p(u,v,TOP+.6),-UP,1.0);assert q and abs(q.z-TOP)<.003,(u,v,q);ret+=1
 old=oldcheck(scene,layers) if check_old else {}
 return dict(new_visible_meshes=10,hidden_reversible_cutter=1,pale_blocks=4,blue_gray_segments=6,nominal_peak=TOP,
             current_surface_rays=count,negative_gap_rays=gap,retained_roof_rays=ret,nominal_cut_volume=round(exp,3),old_courtyard_check=old)
