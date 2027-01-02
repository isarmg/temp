"""B023 southwest stone pier: physical shallow vertical slots, three school photos."""
import bpy,bmesh,math
from mathutils import Vector
from build_east_gate import Batches
COL="B023 · 西南石墩高位实凹窄窗"
P="B023西南窄窗 · "
CUT=P+"可逆切型"
MOD=P+"局部真凹"
MASK=P+"仅已见高位旧贴面"
LINER=P+"深槽内缘"
GLASS=P+"内退深玻璃"
FRAME=P+"内侧细梃"
STONE="B023 · 北楼 · 西南角石材"
MAIN="B023 · 北楼 · 南翼"
WSEAM="B023 · 西南角西立面 · 石缝"
SSEAM="B023 · 西南角南立面 · 石缝"
SOURCES="2023校工会摄影224853、2021中心外景137438、2024中心官方256313，西南角西/南两轴高位真凹窄窗。"
A=math.atan(.04)
C=Vector((-140.02,169.54,0))
U=Vector((math.cos(A),math.sin(A),0));V=Vector((-U.y,U.x,0))
STEP=(42.94-1.04)/13
ROWS=tuple(1.04+(i+.5)*STEP for i in range(13))
FACES=(("W",-27.15,7.35),("S",1.64,-23.2))
H=STEP*.73
def p(side,axis,t,d,z):return C+U*(axis-d if side=="W" else t)+V*(t if side=="W" else axis-d)+Vector((0,0,z))
def out(side):return -U if side=="W" else -V
def box(g,face,n,m,t,d,z,w,b,h):
 side,axis,_=face;pt=p(side,axis,t,d,z);g.box(n,m,*pt,b if side=="W" else w,w if side=="W" else b,h,A)
def ray(s,face,t,z):
 side,axis,_=face
 return s.ray_cast(bpy.context.evaluated_depsgraph_get(),p(side,axis,t,.85,z),-out(side),distance=1.55)
def probe(s,face,t,z,n,d=None,tol=.014):
 ok,q,_,_,ob,_=ray(s,face,t,z)
 assert ok and ob.name.startswith(n),(face,t,z,n,ob.name if ob else None)
 if d is not None:assert abs((q-p(face[0],face[1],t,d,z)).dot(out(face[0])))<tol,(face,t,z,d,q)
 return q
def old(s,f):
 tag="西南角西立面"if f[0]=="W"else"西南角南立面"
 return [o for o in s.objects if o.name.startswith("B023 · "+tag+" · 竖向窄窗")]
def vol(o,eval=False):
 eo=o.evaluated_get(bpy.context.evaluated_depsgraph_get())if eval else None
 me=eo.to_mesh()if eval else o.data;bm=bmesh.new();bm.from_mesh(me);assert all(e.is_manifold for e in bm.edges),o.name;v=bm.calc_volume(signed=True);bm.free()
 if eval:eo.to_mesh_clear()
 return v
def apply(s,data=None):
 assert COL not in bpy.data.collections
 root=next(o for o in s.objects if o.get("档案编号")=="B023");assert root.get("地图ID")=="w299166909"
 stone=s.objects[STONE];main=s.objects[MAIN]
 for f in FACES:
  assert len(old(s,f))==3
  for z in ROWS[3:]:
   probe(s,f,f[2],z,"B023 · 西南角"+("西" if f[0]=="W"else"南")+"立面 · 竖向窄窗 · 玻璃",.1535)
 c=bpy.data.collections.new(COL);s.collection.children.link(c);c["依据"]=SOURCES
 g=Batches(c)
 for f in FACES:
  for z in ROWS[3:]:box(g,f,CUT,stone.data.materials[0],f[2],-.025,z,.65,.80,H)
 cutter=g.flush()[0];cutter.hide_set(True);cutter.hide_render=True;cutter.display_type="WIRE";cutter["依据"]=SOURCES
 for ob in(stone,main,s.objects[WSEAM],s.objects[SSEAM]):
  m=ob.modifiers.new(MOD,"BOOLEAN");m.object=cutter;m.operation="DIFFERENCE";m.solver="EXACT"
 # Preserve original low row boxes and existing opposite wall geometry.
 total=0
 for f in FACES:
  for ob in old(s,f):
   assert len(ob.data.vertices)==13*8
   ids=[]
   for i in range(0,len(ob.data.vertices),8):
    v=[ob.matrix_world@ob.data.vertices[j].co for j in range(i,i+8)]
    if sum(q.z for q in v)/8>10.0:ids.extend(range(i,i+8))
   assert len(ids)==80,(ob.name,len(ids))
   vg=ob.vertex_groups.new(name=MASK);vg.add(ids,1.,"REPLACE")
   m=ob.modifiers.new(MASK,"MASK");m.vertex_group=vg.name;m.invert_vertex_group=True;total+=len(ids)
 c["可逆遮罩顶点"]=total
 g=Batches(c)
 stone_m=stone.data.materials[0];dark=bpy.data.materials["B023 · 深色衬板"];glass=bpy.data.materials["B023 · 镀膜玻璃 1"];frame=bpy.data.materials["B023 · 拉丝铝压条"]
 for f in FACES:
  t=f[2]
  for z in ROWS[3:]:
   box(g,f,LINER,dark,t,-.405,z,.65,.038,H)
   for sign in(-1,1):
    box(g,f,LINER,stone_m,t+sign*.299,-.20,z,.052,.40,H)
    box(g,f,LINER,stone_m,t,-.20,z+sign*(H-.052)/2,.65,.40,.052)
   box(g,f,GLASS,glass,t,-.365,z,.546,.046,H-.12)
   for sign in(-1,1):box(g,f,FRAME,frame,t+sign*.25,-.348,z,.041,.071,H-.12)
   box(g,f,FRAME,frame,t,-.345,z-.23,.546,.063,.057)
 for o in g.flush():o["依据"]=SOURCES
 bpy.context.view_layer.update();return check(s,data)
def check(s,data=None):
 c=bpy.data.collections[COL];stone=s.objects[STONE];main=s.objects[MAIN]
 assert all(s.objects[n].modifiers[MOD].object==c.objects[CUT] for n in(STONE,MAIN,WSEAM,SSEAM))
 assert all(vol(o)>0 for o in c.objects)
 dg=bpy.context.evaluated_depsgraph_get()
 for f in FACES:
  for ob in old(s,f):assert len(ob.evaluated_get(dg).data.vertices)==24 and ob.modifiers[MASK].type=="MASK"
 n=0;control=0
 for f in FACES:
  t=f[2]
  for z in ROWS[3:]:
   for x in(-.15,0,.15):
    for h in(-.65,.07,.65):
     probe(s,f,t+x,z+h,GLASS,-.342);n+=1
   probe(s,f,t,z-.23,FRAME,-.3135);n+=1
   for x in(-.43,.43):
    probe(s,f,t+x,z+.19,STONE,0.);control+=1
  for z in ROWS[:3]:
   probe(s,f,t,z,"B023 · 西南角"+("西" if f[0]=="W"else"南")+"立面 · 竖向窄窗 · 玻璃",.1535);control+=1
 a=vol(stone)-vol(stone,True);b=vol(main)-vol(main,True)
 assert a>10 and b>4,(a,b)
 return {"editable_meshes":len(c.objects),"real_upper_slots":20,"actual_inner_glass_and_frame_probes":n,"original_side_wall_and_low_rows_probes":control,"masked_old_vertices":int(c["可逆遮罩顶点"]),"actual_corner_cut_volume_m3":round(a,4),"actual_internal_wing_cut_volume_m3":round(b,4)}
