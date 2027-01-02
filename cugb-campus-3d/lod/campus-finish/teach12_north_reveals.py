"""B019 north wall: lower visible real shallow window reveals, not façade overlays."""
import bpy,bmesh,math
from mathutils import Vector
from build_east_gate import Batches
COL="B019 · 北墙实见窗洞"
P="B019北窗 · "
WALL="B019 · 教12楼 · 南北正面"
CUT=P+"切型"
MOD=P+"可逆凹口"
MASK=P+"仅北侧低四层遮罩"
GLASS=P+"内退玻璃"
FRAME=P+"浅色窗框"
BACK=P+"洞口内缘"
SOURCE="校方074/b与073/b分别观察北立面和东北转角；074/l及073/l为相邻立面补核。只修改可辨北面低四层窗；不外推楼内。"
WIN=tuple((i,j,(i-3)*3.586,2.076+j*3.082,2.172 if j==0 else 2.108,1.845)for j in range(4)for i in range(7)if (i,j)!=(3,0))
def coords(data):
 r=next(b for b in data["buildings"]if b.get("archive_code")=="B019")
 by=sorted(r["polygon"][0],key=lambda p:p[1]);sw,se=sorted(by[:2]);nw,ne=sorted(by[2:]);z=r["base"]+.04
 a=tuple(Vector((*q,z))for q in(sw,se,nw,ne));u=(a[3]-a[2]).normalized();return a,Vector((-u.y,u.x,0))
def p(f,t,d,z):
 (sw,se,nw,ne),_=f;s=.5+t/34.8;q=1+d/33
 return sw.lerp(se,s).lerp(nw.lerp(ne,s),q)+Vector((0,0,z))
def box(g,f,n,m,t,d,z,w,b,h):
 v=[p(f,x,y,a)for a in(z-h/2,z+h/2)for x,y in((t-w/2,d-b/2),(t+w/2,d-b/2),(t+w/2,d+b/2),(t-w/2,d+b/2))]
 g.surf(n,m,[tuple(q)for q in v],((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)))
def batches(s):
 return [o for o in s.objects if o.name.startswith("B019 · 南北立面 · ") and any(q in o.name for q in("阴缝","玻璃","窗框","横梃","竖梃"))]
def select(o):
 assert len(o.data.vertices)%8==0
 ids=[]
 for a in range(0,len(o.data.vertices),8):
  vs=[o.matrix_world@o.data.vertices[i].co for i in range(a,a+8)]
  if min(v.y for v in vs)>250.0 and max(v.z for v in vs)<12.50:ids.extend(range(a,a+8))
 return ids
def ray(s,f,t,z,side=1):
 if side==1:src=p(f,t,.80,z);direction=-f[1]
 else:src=p(f,t,-33.80,z);direction=f[1]
 return s.ray_cast(bpy.context.evaluated_depsgraph_get(),src,direction,distance=1.65)
def probe(s,f,t,z,n,d=None,side=1):
 ok,q,_,_,o,_=ray(s,f,t,z,side)
 assert ok and o.name.startswith(n),(t,z,n,o.name if o else None)
 if d is not None:assert abs((q-p(f,t,d,z)).dot(f[1]))<.025,(t,z,d,q)
 return q
def apply(s,data):
 assert COL not in bpy.data.collections;f=coords(data);wall=s.objects[WALL];assert len(wall.data.vertices)==8
 old=batches(s);assert len(old)==10,(len(old),[o.name for o in old])
 # Baseline actual façade overlay: old glass projects, wall remains solid.
 for i,j,t,z,w,h in WIN:probe(s,f,t+.33,z+.22,"B019 · 南北立面 · 玻璃",.0845)
 c=bpy.data.collections.new(COL);s.collection.children.link(c);c["依据"]=SOURCE
 tile=wall.data.materials[0];edge=bpy.data.materials["教学楼 · 浅色铝合金"];dark=bpy.data.materials["教学楼 · 缝隙和风口"]
 g=Batches(c)
 for i,j,t,z,w,h in WIN:box(g,f,CUT,tile,t,.19,z,w+.075,.70,h+.075)
 ob=g.flush()[0];ob.hide_set(True);ob.hide_render=True;ob.display_type="WIRE";ob["依据"]=SOURCE
 m=wall.modifiers.new(MOD,"BOOLEAN");m.operation="DIFFERENCE";m.solver="EXACT";m.object=ob
 total=0
 for o in old:
  ids=select(o);assert ids,o.name;total+=len(ids)
  vg=o.vertex_groups.new(name=MASK);vg.add(ids,1.,"REPLACE");m=o.modifiers.new(MASK,"MASK");m.vertex_group=vg.name;m.invert_vertex_group=True
 assert total==27*8*8,total;c["原北窗被可逆隐藏顶点"]=total
 g=Batches(c)
 for i,j,t,z,w,h in WIN:
  # Physical recess approximately 0.16m, glazing face lies 0.105m in.
  box(g,f,BACK,dark,t,-.145,z,w+.075,.030,h+.075)
  for q in(-1,1):
   box(g,f,BACK,tile,t+q*(w+.025)/2,-.066,z,.050,.132,h+.075)
   box(g,f,BACK,tile,t,-.066,z+q*(h+.025)/2,w+.075,.132,.050)
  glass=bpy.data.materials["教学楼 · 分片玻璃 "+str((i+j)%6)]
  box(g,f,GLASS,glass,t,-.125,z,w-.085,.040,h-.085)
  for q in(-1,1):
   box(g,f,FRAME,edge,t+q*(w-.045)/2,-.046,z,.068,.115,h)
   box(g,f,FRAME,edge,t,-.046,z+q*(h-.045)/2,w,.115,.068)
  box(g,f,FRAME,edge,t,-.055,z+h*.263,w,.096,.057)
  box(g,f,FRAME,edge,t,-.055,z,.067,.096,h)
 for o in g.flush():o["依据"]=SOURCE
 bpy.context.view_layer.update();return check(s,data)
def volume(o,evaluated=False):
 evaluated_o=o.evaluated_get(bpy.context.evaluated_depsgraph_get()) if evaluated else None
 me=evaluated_o.to_mesh() if evaluated else o.data
 bm=bmesh.new();bm.from_mesh(me);assert all(e.is_manifold for e in bm.edges),o.name;r=bm.calc_volume(signed=True);bm.free()
 if evaluated:evaluated_o.to_mesh_clear()
 return r
def check(s,data):
 f=coords(data);c=bpy.data.collections[COL];wall=s.objects[WALL];assert wall.modifiers[MOD].object==c.objects[CUT]
 dep=bpy.context.evaluated_depsgraph_get()
 assert all(volume(o)>0 for o in c.objects)
 assert all(o.modifiers[MASK].type=="MASK" and len(o.evaluated_get(dep).data.vertices)<len(o.data.vertices) for o in batches(s))
 cnt=0
 for i,j,t,z,w,h in WIN:
  live=0
  for xx in(-.68,-.56,-.42,-.17,.17,.42,.56,.68):
   for dz in(-.39,-.12,.08,.23,.64):
    ok,pt,_,_,ob,_=ray(s,f,t+xx,z+dz)
    if ok and ob.name.startswith(GLASS):
     probe(s,f,t+xx,z+dz,GLASS,-.105);live+=1;cnt+=1
    else:
     assert ok and (ob.name.startswith(FRAME) or any(a in ob.name for a in("室外机","立管","回弯管","细栏","风机","风口","机位","空调","外机","窗台","绿篱","门牌","楼牌"))),(i,j,xx,dz,ob.name if ob else None)
  assert live>=12,(i,j,live)
  liveframe=0
  for xx,dz in ((0,.05),(.4,h*.263),(-.4,h*.263),(.6,h*.263),(-.6,h*.263)):
   ok,pt,_,_,ob,_=ray(s,f,t+xx,z+dz)
   if ok and ob.name.startswith(FRAME):
    probe(s,f,t+xx,z+dz,FRAME,-.007);cnt+=1;liveframe+=1
  assert liveframe>=1,(i,j)
 controls=0
 for i in range(6):
  for j in range(4):
   t=(i-2.5)*3.586;z=2.076+j*3.082
   probe(s,f,t,z+.84 if (i,j)==(5,1) else z,WALL,0.);controls+=1
 for j in range(4,7):
  for i in range(7):
   t=(i-3)*3.586;z=2.076+j*3.082
   probe(s,f,t+.33,z+.22,"B019 · 南北立面 · 玻璃",.0845);controls+=1
 for j in range(7):
  for i in range(7):
   t=(i-3)*3.586;z=2.076+j*3.082
   probe(s,f,t+.33,z+.22,"B019 · 南北立面 · 玻璃",side=-1);controls+=1
 delta=volume(wall)-volume(wall,True);assert delta>12
 return {"new_pane_count":len(WIN),"actual_new_face_probes":cnt,"unchanged_wall_unsupported_rows_and_south_probes":controls,"masked_original_vertices":int(c["原北窗被可逆隐藏顶点"]),"actual_wall_cut_volume_m3":round(delta,4),"editable_meshes":len(c.objects)}
