"""B006 southern west end: one newly confirmed third-row recessed window."""
import math,bpy,bmesh
from mathutils import Vector
from build_east_gate import Batches
from refine_teach5_west_south import (get_context,coords,AXES,W,H,D0,D1,X0,X1,WINDOWS_Z)
from refine_teaching_5 import FIRST,PITCH
COL='B006 · 教5楼 | 西南端翼第三排可辨窗'
MARK='B006西南翼第三排实证'
TARGET='教5西南端翼 · 保留原墙轮廓 · 实墙'
MASK='西南端翼第三排 · 原下墙可逆局部遮罩'
PREFIX='教5西南三排'
X=AXES[2];Z=FIRST+PITCH;A=X-W/2;B=X+W/2;TOP=WINDOWS_Z[0]
SOURCE='校方2026-10-29/30秋运会01142846oc0j.jpg及2026-12-07雪景071723283eyc.jpg，共同实见南端翼自上第三排第3轴窗。'
def ref(scene,layers):
 root,old,orig,u,v=get_context(scene,layers)
 o=scene.objects[TARGET];assert o.parent==root and len(o.data.vertices)==24 and len(o.data.polygons)==18
 vals=[coords(o.matrix_world@p.co,orig,u,v) for p in o.data.vertices[:8]]
 bounds=tuple(y for q in zip(*vals) for y in (min(q),max(q)))
 assert all(abs(a-b)<.001 for a,b in zip(bounds,(X0,X1,D0,D1,0,TOP)))
 assert sum(all(i<8 for i in p.vertices) for p in o.data.polygons)==6
 assert all(all(i<8 for i in p.vertices) or all(i>=8 for i in p.vertices) for p in o.data.polygons)
 return root,o,orig,u,v
def apply_teach5_south_lower_2027(scene,layers):
 if bpy.data.collections.get(COL):return check_teach5_south_lower_2027(scene,layers)
 root,old,orig,u,v=ref(scene,layers);assert not old.modifiers.get(MASK)
 dep=bpy.context.evaluated_depsgraph_get()
 for x in (X-.24,X,X+.24):
  h,p,_,_,ob,_=scene.ray_cast(dep,orig+u*x+v*(D0-.26)+Vector((0,0,Z+.60)),v,distance=.7)
  assert h and ob==old and abs(coords(p,orig,u,v)[1]-D0)<.001
 c=bpy.data.collections.new(COL);root.users_collection[0].children.link(c);c['参考']=SOURCE;c['范围']='仅第3轴新实见浅凹窗，余三轴及更低墙、裙、外机不猜；旧下墙几何保留可逆遮罩。'
 g=Batches(c);angle=math.atan2(u.y,u.x)
 mats={'wall':old.active_material,'sill':bpy.data.materials['教5楼 · 石材收口'],'dark':bpy.data.materials['教5楼 · 室内与下口'],'frame':bpy.data.materials['教5楼 · 灰铝窗框'],'glass0':bpy.data.materials['教5楼 · 青灰窗 01'],'glass1':bpy.data.materials['教5楼 · 青灰窗 03']}
 def box(name,key,a,b,d,e,lo,hi):
  w=orig+u*((a+b)/2)+v*((d+e)/2)+Vector((0,0,(lo+hi)/2))
  g.box(PREFIX+' · '+name,mats[key],*w,b-a,e-d,hi-lo,angle)
 for name,a,b,lo,hi in (('下实墙',X0,X1,0,Z),('上实墙',X0,X1,Z+H,TOP),('左实墙',X0,A,Z,Z+H),('右实墙',B,X1,Z,Z+H)):
  box(name,'wall',a,b,D0,D1,lo,hi)
 box('暗衬','dark',A,B,D0+.335,D0+.390,Z,Z+H)
 box('窗台','sill',A-.035,B+.035,D0-.065,D0+.270,Z-.065,Z)
 for name,a,b,lo,hi in (('左石返',A,A+.055,Z,Z+H),('右石返',B-.055,B,Z,Z+H),('上石返',A+.055,B-.055,Z+H-.055,Z+H)):
  box(name,'wall',a,b,D0,D0+.285,lo,hi)
 ia,ib=A+.055,B-.055;fw=.06
 for i,x in enumerate((ia+fw/2,X,ib-fw/2)):
  box(f'竖框{i+1}','frame',x-fw/2,x+fw/2,D0+.110,D0+.174,Z,Z+H-.055)
 for i,(lo,hi) in enumerate(((Z,Z+.055),(Z+H*.75-.025,Z+H*.75+.025),(Z+H-.110,Z+H-.055))):
  for a,b in ((ia+fw,X-fw/2),(X+fw/2,ib-fw)):
   box(f'横框{i+1}','frame',a,b,D0+.110,D0+.174,lo,hi)
 for key,(a,b) in zip(('glass0','glass1'),((ia+fw,X-fw/2),(X+fw/2,ib-fw))):
  for lo,hi in ((Z+.055,Z+H*.75-.025),(Z+H*.75+.025,Z+H-.110)):
   box('玻璃',key,a,b,D0+.178,D0+.203,lo,hi)
 for o in g.flush():
  o.data.transform(root.matrix_world.inverted());o.parent=root;o[MARK]=True;o['参考']=SOURCE
 grp=old.vertex_groups.new(name=MASK);grp.add(list(range(8)),1.,'REPLACE')
 mod=old.modifiers.new(MASK,'MASK');mod.vertex_group=grp.name;mod.invert_vertex_group=True;mod.use_smooth=False
 bpy.context.view_layer.update()
 return check_teach5_south_lower_2027(scene,layers)
def check_teach5_south_lower_2027(scene,layers):
 root,old,orig,u,v=ref(scene,layers);c=bpy.data.collections[COL];assert len(c.objects)==17
 dep=bpy.context.evaluated_depsgraph_get();grp=old.vertex_groups[MASK];mod=old.modifiers[MASK]
 assert mod.type=='MASK' and mod.vertex_group==grp.name and mod.invert_vertex_group and mod.show_render and mod.show_viewport
 assert {p.index for p in old.data.vertices if any(g.group==grp.index and g.weight==1 for g in p.groups)}==set(range(8))
 ev=old.evaluated_get(dep).data;assert len(ev.vertices)==16 and len(ev.polygons)==12
 from collections import Counter
 f=lambda me,pp:Counter(tuple(sorted(tuple(round(k,5) for k in me.vertices[i].co) for i in p.vertices)) for p in pp)
 assert f(ev,ev.polygons)==f(old.data,[p for p in old.data.polygons if min(p.vertices)>=8])
 for o in c.objects:
  assert o.parent==root and o.type=='MESH' and o.get(MARK) and not o.hide_render
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0;bm.free()
  for p in o.data.vertices:
   x,d,z=coords(o.matrix_world@p.co,orig,u,v)
   assert X0-.001<=x<=X1+.001 and D0-.066<=d<=D1+.001 and -.001<=z<=TOP+.001
 def see(x,z,kind,depth,new=True):
  h,p,_,_,ob,_=scene.ray_cast(dep,orig+u*x+v*(D0-.26)+Vector((0,0,z)),v,distance=.7)
  assert h and ob.name.startswith(PREFIX+' · '+kind) and bool(ob.get(MARK))==new,(x,z,kind,ob.name if h else None)
  assert abs(coords(p,orig,u,v)[1]-D0-depth)<.001
 glass=0
 for dx in (-.25,.25):
  for dy in (.60,H*.87):see(X+dx,Z+dy,'玻璃',.178);glass+=1
 see(X,Z+.60,'竖框2',.110);see(X+.24,Z+H*.75,'横框2',.110);see(X,Z-.033,'窗台',-.065)
 wall=0
 for x in AXES:
  for z in (5.8,9.9,11.):
   if x==X and z==9.9:see(x,z,'竖框2',.110);continue
   label='下实墙' if z<Z else '上实墙' if z>Z+H else '左实墙' if x<A else '右实墙'
   see(x,z,label,0.);wall+=1
 for x,k in ((A-.04,'左实墙'),(B+.04,'右实墙')):
  see(x,Z+.6,k,0.);wall+=1
 return {'new_observed_opening':1,'closed_editable_meshes':17,'old_lower_component_masked_vertices':8,'old_upper_components_preserved_vertices':16,'native_pane_probes':glass,'native_frame_probes':3,'native_sill_probes':1,'retained_wall_probes':wall}
