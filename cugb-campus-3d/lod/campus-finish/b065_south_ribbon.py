"""B065 museum south wall from two real public panorama sites, true shallow ribbon recess."""
import bpy,bmesh,math
from mathutils import Vector
from build_east_gate import Batches
COL="B065 · 南面实见连续窗及石材"
P="B065南窗 · "
CUT=P+"连续窗切型"
MOD=P+"可逆浅凹"
GLASS=P+"上下排内退玻璃"
FRAME=P+"深框"
LINER=P+"窗洞内缘"
PANEL=P+"浅暖灰石板"
FINISH=P+"深层缝"
SOURCE="校方084/f近景和086/r独立跨路视角共同见南墙低横窗与浅石裙；085/r辅助位置，未推室内。"
A,B=5.10,19.00
SILL,HEAD=1.28,2.55
TOP=11.33
N=17
TILES=25
def face(data):
 rec=next(r for r in data["buildings"]if r.get("archive_code")=="B065")
 a,b=(Vector((*rec["polygon"][0][i],0))for i in(2,1))
 t=(b-a).normalized();n=Vector((t.y,-t.x,0));return a,t,n,(b-a).length
def p(f,u,d,z):
 a,t,n,_=f;return a+t*u+n*d+Vector((0,0,z))
def bx(g,f,n,m,u0,u1,d0,d1,z0,z1):
 v=[p(f,u,d,z)for z in(z0,z1)for u,d in((u0,d0),(u1,d0),(u1,d1),(u0,d1))]
 # South local frame is left-handed; reverse face winding.
 g.surf(n,m,[tuple(q)for q in v],((0,1,2,3),(7,6,5,4),(4,5,1,0),(5,6,2,1),(6,7,3,2),(7,4,0,3)))
def vol(o,eval=False):
 eo=o.evaluated_get(bpy.context.evaluated_depsgraph_get()) if eval else None
 me=eo.to_mesh()if eval else o.data;bm=bmesh.new();bm.from_mesh(me)
 assert all(e.is_manifold for e in bm.edges),o.name
 v=bm.calc_volume(signed=True);bm.free()
 if eval:eo.to_mesh_clear()
 return v
def root(s):return next(o for o in s.objects if o.get("档案编号")=="B065")
def ray(s,f,u,z):return s.ray_cast(bpy.context.evaluated_depsgraph_get(),p(f,u,.60,z),-f[2],distance=1.20)
def probe(s,f,u,z,name,d,tol=.012):
 ok,q,_,_,o,_=ray(s,f,u,z);assert ok and o.name.startswith(name),(u,z,name,o.name if o else None)
 assert abs((q-p(f,u,d,z)).dot(f[2]))<tol,(u,z,d,q)
 return q
def mat(name):return bpy.data.materials["史馆 · "+name]
def ribbon_parts(g,f):
 ma=mat("浅暖灰板 A");mb=mat("浅暖灰板 B");mc=mat("浅暖灰板 C");dark=mat("压黑胶缝");metal=mat("墨黑铝框");glass=mat("烟色反射玻璃")
 # Full south face shares the visible stone wall treatment, but only the
 # directly seen continuous window extent gets physical glass.
 end=f[3]-.075;start=.075
 # Horizontal joints continue form from adjacent photographed stone skins.
 levels=(.045,.64,SILL-.025,HEAD+.025,3.45,4.47,5.49,6.51,7.72,8.76,9.80,10.82,TOP)
 for j,(lo,hi) in enumerate(zip(levels,levels[1:])):
  regions=((start,A-.025),(B+.025,end)) if j==2 else ((start,end),)
  for a,b in regions:
   bx(g,f,FINISH,dark,a,b,.006,.049,lo,hi)
   num=max(1,round((b-a)/.84))
   for i in range(num):
    l=a+(b-a)*i/num;r=a+(b-a)*(i+1)/num
    if lo in (3.45,7.72):lo2=lo+.057
    else:lo2=lo+.008
    bx(g,f,PANEL,(ma,mb,mc)[(i+j*2)%3],l+.007,r-.007,.039,.130,lo2,hi-.008)
 # Physical window sill, back, soffit, side edges.
 bx(g,f,LINER,dark,A,B,-.180,-.151,SILL,HEAD)
 bx(g,f,LINER,ma,A-.035,B+.035,-.14,.15,SILL-.05,SILL+.040)
 bx(g,f,LINER,ma,A-.025,B+.025,-.14,.13,HEAD-.035,HEAD+.044)
 for a,b in ((A-.026,A+.025),(B-.025,B+.026)):bx(g,f,LINER,ma,a,b,-.145,.13,SILL,HEAD)
 # Two narrow vertical pane rows separated by a true horizontal transom.
 zmid=SILL+(HEAD-SILL)*.43
 for i in range(N):
  a=A+(B-A)*i/N;b=A+(B-A)*(i+1)/N
  for lo,hi in ((SILL+.064,zmid-.034),(zmid+.034,HEAD-.064)):
   bx(g,f,GLASS,glass,a+.042,b-.042,-.08,-.04,lo,hi)
 for i in range(N+1):
  a=A+(B-A)*i/N
  bx(g,f,FRAME,metal,a-.030,a+.030,-.08,.025,SILL+.035,HEAD-.035)
 for z in (SILL+.054,zmid,HEAD-.054):
  bx(g,f,FRAME,metal,A,B,-.08,.025,z-.027,z+.027)
def apply(s,data):
 assert COL not in bpy.data.collections;f=face(data);r=root(s);assert len(r.data.vertices)==8 and r.get("地图ID")=="w980542746"
 for u in(6.,10.,15.,18.):
  for z in(1.65,2.21):probe(s,f,u,z,r.name,0.)
 c=bpy.data.collections.new(COL);s.collection.children.link(c);c["依据"]=SOURCE
 g=Batches(c);bx(g,f,CUT,r.data.materials[0],A,B,-.19,.36,SILL,HEAD)
 co=g.flush()[0];co.hide_set(True);co.hide_render=True;co.display_type="WIRE";co["依据"]=SOURCE
 mod=r.modifiers.new(MOD,"BOOLEAN");mod.object=co;mod.operation="DIFFERENCE";mod.solver="EXACT"
 g=Batches(c);ribbon_parts(g,f)
 for o in g.flush():o["依据"]=SOURCE
 bpy.context.view_layer.update();return check(s,data)
def check(s,data):
 f=face(data);c=bpy.data.collections[COL];r=root(s);assert r.modifiers[MOD].object==c.objects[CUT]
 assert all(vol(o)>0 for o in c.objects)
 new=0
 zmid=SILL+(HEAD-SILL)*.43
 for i in range(N):
  a=A+(B-A)*i/N;b=A+(B-A)*(i+1)/N
  for u in(a+.23*(b-a),a+.50*(b-a),a+.77*(b-a)):
   for z in(SILL+.19,SILL+.36,zmid+.15,HEAD-.18):
    probe(s,f,u,z,GLASS,-.04);new+=1
  probe(s,f,(a+b)/2,zmid,FRAME,.025);new+=1
 for i in range(1,N):
  u=A+(B-A)*i/N
  probe(s,f,u,zmid+.25,FRAME,.025);new+=1
 for u in(A,B):probe(s,f,u,zmid+.25,LINER,.13);new+=1
 skin=0
 for u in(2.20,4.20,6.20,8.20,10.20,12.20,14.20,16.20,18.20,20.20):
  for z in(.35,.95,3.1,4.15,5.1,6.1,7.1,8.3,9.35,10.35,11.10):
   ok,q,_,_,o,_=ray(s,f,u,z);assert ok and (o.name.startswith(PANEL) or o.name.startswith(FINISH)),(u,z,o.name if o else None)
   assert .045<(q-p(f,u,0,z)).dot(f[2])<.14;skin+=1
 for u in(2.,4.,19.6,20.1):
  for z in(1.68,2.22):probe(s,f,u,z,PANEL,.13);skin+=1
 delta=vol(r)-vol(r,True);assert abs(delta-(B-A)*(HEAD-SILL)*.19)<.03,delta
 return {"editable_meshes":len(c.objects),"actual_glazing_frame_rays":new,"stone_wall_rays":skin,"window_span_m":round(B-A,2),"nominal_two_row_panes":N*2,"real_cut_volume_m3":round(delta,4)}
