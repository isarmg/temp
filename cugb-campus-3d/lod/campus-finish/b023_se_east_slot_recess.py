"""B023 southeast stone pier: two evidence-visible vertical rows of physical shallow slots."""
import bpy
from mathutils import Vector
from build_east_gate import Batches
from b023_sw_slot_recess import A,C,U,V,ROWS,H,vol
COL="B023 · 东南石墩东面高位实凹窄窗"
P="B023东南东面窄窗 · "
CUT=P+"可逆切型"
MOD=P+"局部真凹"
MASK=P+"仅已见高位旧贴面"
LINER=P+"深槽内缘"
GLASS=P+"内退深玻璃"
FRAME=P+"内侧细梃"
STONE="B023 · 北楼 · 东南角石材"
SEAM="B023 · 东南角东立面 · 石缝"
OLD="B023 · 东南角东立面 · 竖向窄窗"
SOURCES="校方全景107/b、107/u、106/l，东南角东面双轴中高位真凹窄窗。"
AX=26.75
AXES=(5.93,7.12)
def p(t,d,z):return C+U*(AX+d)+V*t+Vector((0,0,z))
def box(g,n,m,t,d,z,w,b,h): g.box(n,m,*p(t,d,z),b,w,h,A)
def probe(s,t,z,n,d=None,tol=.014):
 ok,q,_,_,ob,_=s.ray_cast(bpy.context.evaluated_depsgraph_get(),p(t,.85,z),-U,distance=1.55)
 assert ok and ob.name.startswith(n),(t,z,n,ob.name if ob else None)
 if d is not None:assert abs((q-p(t,d,z)).dot(U))<tol,(t,z,d,q)
def old(s):return [o for o in s.objects if o.name.startswith(OLD)]
def south_controls(s):
 for z in ROWS:
  origin=C+U*23.2+V*(1.64-.85)+Vector((0,0,z))
  ok,q,_,_,o,_=s.ray_cast(bpy.context.evaluated_depsgraph_get(),origin,V,distance=1.55)
  assert ok and o.name.startswith("B023 · 东南角南立面 · 竖向窄窗 · 玻璃"),(z,o.name if o else None)
  assert abs((q-(C+U*23.2+V*(1.64-.1535)+Vector((0,0,z)))).dot(V))<.014
 return len(ROWS)
def apply(s,data=None):
 assert COL not in bpy.data.collections
 root=next(o for o in s.objects if o.get("档案编号")=="B023");assert root.get("地图ID")=="w299166909"
 stone=s.objects[STONE]
 assert len(old(s))==3
 for t in AXES:
  for z in ROWS:probe(s,t,z,OLD+" · 玻璃",.1535)
 south_controls(s)
 c=bpy.data.collections.new(COL);s.collection.children.link(c);c["依据"]=SOURCES
 g=Batches(c)
 for t in AXES:
  for z in ROWS[3:]:box(g,CUT,stone.data.materials[0],t,-.025,z,.65,.80,H)
 cutter=g.flush()[0];cutter.hide_set(True);cutter.hide_render=True;cutter.display_type="WIRE";cutter["依据"]=SOURCES
 for ob in(stone,s.objects[SEAM]):
  m=ob.modifiers.new(MOD,"BOOLEAN");m.object=cutter;m.operation="DIFFERENCE";m.solver="EXACT"
 total=0
 for ob in old(s):
  assert len(ob.data.vertices)==26*8
  ids=[]
  for i in range(0,len(ob.data.vertices),8):
   v=[ob.matrix_world@ob.data.vertices[j].co for j in range(i,i+8)]
   if sum(q.z for q in v)/8>10.:ids.extend(range(i,i+8))
  assert len(ids)==160,(ob.name,len(ids))
  vg=ob.vertex_groups.new(name=MASK);vg.add(ids,1.,"REPLACE")
  m=ob.modifiers.new(MASK,"MASK");m.vertex_group=vg.name;m.invert_vertex_group=True;total+=len(ids)
 c["可逆遮罩顶点"]=total
 g=Batches(c)
 stone_m=stone.data.materials[0];dark=bpy.data.materials["B023 · 深色衬板"];glass=bpy.data.materials["B023 · 镀膜玻璃 1"];frame=bpy.data.materials["B023 · 拉丝铝压条"]
 for t in AXES:
  for z in ROWS[3:]:
   box(g,LINER,dark,t,-.405,z,.65,.038,H)
   for sign in(-1,1):
    box(g,LINER,stone_m,t+sign*.299,-.20,z,.052,.40,H)
    box(g,LINER,stone_m,t,-.20,z+sign*(H-.052)/2,.65,.40,.052)
   box(g,GLASS,glass,t,-.365,z,.546,.046,H-.12)
   for sign in(-1,1):box(g,FRAME,frame,t+sign*.25,-.348,z,.041,.071,H-.12)
   box(g,FRAME,frame,t,-.345,z-.23,.546,.063,.057)
 for o in g.flush():o["依据"]=SOURCES
 bpy.context.view_layer.update();return check(s,data)
def check(s,data=None):
 c=bpy.data.collections[COL];stone=s.objects[STONE]
 for name in(STONE,SEAM):
  m=s.objects[name].modifiers[MOD]
  assert m.type=="BOOLEAN" and m.object==c.objects[CUT] and m.operation=="DIFFERENCE" and m.solver=="EXACT" and m.show_viewport and m.show_render
 assert all(vol(o)>0 for o in c.objects)
 dg=bpy.context.evaluated_depsgraph_get()
 for ob in old(s):
  m=ob.modifiers[MASK]
  assert len(ob.evaluated_get(dg).data.vertices)==48 and m.type=="MASK" and m.invert_vertex_group and m.vertex_group==MASK and m.show_viewport and m.show_render
  idx=ob.vertex_groups[MASK].index
  assert sum(any(g.group==idx and g.weight==1 for g in v.groups) for v in ob.data.vertices)==160
 n=0;control=0
 for t in AXES:
  for z in ROWS[3:]:
   for x in(-.15,0,.15):
    for h in(-.65,.07,.65):probe(s,t+x,z+h,GLASS,-.342);n+=1
   probe(s,t,z-.23,FRAME,-.3135);n+=1
   for x in(-.43,.43):probe(s,t+x,z+.19,STONE,0.);control+=1
  for z in ROWS[:3]:probe(s,t,z,OLD+" · 玻璃",.1535);control+=1
 a=vol(stone)-vol(stone,True)
 assert 10<a<15,a
 return {"editable_meshes":len(c.objects),"real_upper_slots":20,"actual_inner_glass_and_frame_probes":n,"original_side_wall_and_low_rows_probes":control,"original_south_face_probes":south_controls(s),"masked_old_vertices":int(c["可逆遮罩顶点"]),"actual_corner_cut_volume_m3":round(a,4)}
