"""Two observed complete open mesh bays on far-east north basketball edge.
Only source-backed x336.6..344.0; no entrance across x347.5–348 or x317–321.
Strict actual old-object, ground and mesh/instance checks; not a safety certification."""
import bpy,bmesh,math,json,hashlib
from array import array
from mathutils import Vector
from mathutils.bvhtree import BVHTree
COL='东场北 · 043-044实见两跨高绿透空围网'
PREFIX='东场北围网043-044 · '
POST=PREFIX+'三根实景立杆'
RAIL=PREFIX+'两跨上界钢框'
WIRE=PREFIX+'两跨透空斜向网丝'
GROUND='OSM 校园地表'
XS=(336.6,340.,344.)
D=.14
SLOPE=(111.64-108.841)/(369.122-274.22)
BOT,TOP=-.020,3.35
LOW,HIGH=.22,3.315
STEP=.12
SRC='043/f、044/f及044/l两独立机位，场内10221976/b,l复核；三杆位置视觉按原石座及北球场边估配；严禁跨真实缺口、不扩全线。'
def edge(x):return 108.841+SLOPE*(x-274.22)
def p(x,z,dy=0.):return Vector((x,edge(x)+D+dy,z))
def sig(o):
 h=hashlib.sha256(repr((o.name,o.type,tuple(tuple(r)for r in o.matrix_world),o.parent.name if o.parent else None,tuple(sorted(c.name for c in o.users_collection)),o.hide_viewport,o.hide_render,tuple((m.name,m.type,m.show_viewport,m.show_render)for m in o.modifiers))).encode())
 if o.type=='MESH':
  for seq,k,dt,n in ((o.data.vertices,'co','f',3),(o.data.edges,'vertices','i',2),(o.data.loops,'vertex_index','i',1),(o.data.polygons,'loop_total','i',1),(o.data.polygons,'material_index','i',1)):
   a=array(dt,[0])*(len(seq)*n);seq.foreach_get(k,a);h.update(len(seq).to_bytes(8,'little'));h.update(a)
  h.update(repr(tuple(m.name if m else None for m in o.data.materials)).encode())
 return h.hexdigest()
def material(name,color):
 m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True;q=m.node_tree.nodes.get('Principled BSDF');q.inputs['Base Color'].default_value=(*color,1);q.inputs['Roughness'].default_value=.76;q.inputs['Metallic'].default_value=.30;return m
def rod(v,f,a,b,r,n=8):
 a,b=Vector(a),Vector(b);d=(b-a).normalized();u=d.cross(Vector((0,0,1)))
 if u.length<.01:u=d.cross(Vector((1,0,0)))
 u.normalize();w=d.cross(u).normalized();k=len(v)
 for q in (a,b):
  v.extend(tuple(q+r*(math.cos(i*math.tau/n)*u+math.sin(i*math.tau/n)*w)) for i in range(n))
 f.append(tuple(k+i for i in range(n-1,-1,-1)));f.append(tuple(k+n+i for i in range(n)))
 for i in range(n):j=(i+1)%n;f.append((k+i,k+j,k+n+j,k+n+i))
def mesh(c,n,v,f,m):
 me=bpy.data.meshes.new(n);me.from_pydata(v,[],f);me.update();bm=bmesh.new();bm.from_mesh(me)
 try:
  bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0;bm.to_mesh(me)
 finally:bm.free()
 o=bpy.data.objects.new(n,me);c.objects.link(o);me.materials.append(m);o['依据']=SRC;return o
def lines():
 # clip both sloping wire families to exact rectangular interior. Diamond lattice is visible through fence.
 for A,B in zip(XS,XS[1:]):
  a=A+.045;b=B-.045;W=b-a;H=HIGH-LOW
  for sign in (-1,1):
   for j in range(-math.ceil(W/STEP)-1,math.ceil((H+W)/STEP)+2):
    k=j*STEP
    low=max(0.,(-k if sign==1 else k-H));hi=min(W,(H-k if sign==1 else k))
    if hi-low<.005:continue
    dy=sign*.003
    yield p(a+low,LOW+sign*low+k,dy),p(a+hi,LOW+sign*hi+k,dy)
def cast(s,d,q,direction,distance):
 h,a,_,_,o,_=s.ray_cast(d,Vector(q),Vector(direction),distance=distance)
 return o.name if h else None,tuple(round(v,6)for v in a) if h else None
def ground(s,d):
 N=0
 for x in XS:
  for dx in (-.033,0,.033):
   for dy in (-.033,0,.033):
    n,z=cast(s,d,p(x+dx,.45,dy),(0,0,-1),.55);assert n==GROUND and abs(z[2]-BOT)<.0003,(x,dx,dy,n,z);N+=1
 return N
def controls(s,d):
 out=[]
 # Real gate gap and narrow observed fence break, old court surface and new east walkway remain unchanged.
 for x in (317.6,318.5,320.,321.35,347.6,348.1,348.5,335.9,344.7):
  for dy in (-.25,.35,1.5):out.append(cast(s,d,p(x,.75,dy),(0,0,-1),.95))
 for i in range(30):
  x=340.+13*(i+.5)/30
  for y in (120.8,121.5):out.append(cast(s,d,(x,y,.75),(0,0,-1),.95))
 return [[n,list(q)if q else None]for n,q in out]
def near(q,eps=.0005):
 lo=(min(XS)-.04-eps,min(p(XS[0],BOT)[1],p(XS[-1],BOT)[1])-.05-eps,BOT-eps)
 hi=(max(XS)+.04+eps,max(p(XS[0],TOP)[1],p(XS[-1],TOP)[1])+.05+eps,TOP+.04+eps)
 return all(max(v[i]for v in q)>=lo[i] and min(v[i]for v in q)<=hi[i]for i in range(3))
def tree(o,m):
 return BVHTree.FromPolygons([m@v.co for v in o.data.vertices],[tuple(f.vertices)for f in o.data.polygons])
def collision(s,d,c):
 ts={o.name:tree(o,o.matrix_world)for o in c.objects};count=0
 def one(o,m,label):
  if o.type!='MESH' or not o.data.polygons or not near([m@Vector(v)for v in o.bound_box]):return 0
  vv=[m@q.co for q in o.data.vertices];vs=[];fs=[];idx={}
  for f in o.data.polygons:
   if not near([vv[i]for i in f.vertices]):continue
   face=[]
   for i in f.vertices:
    if i not in idx:idx[i]=len(vs);vs.append(vv[i])
    face.append(idx[i])
   fs.append(face)
  if fs:
   b=BVHTree.FromPolygons(vs,fs)
   for n,t in ts.items():assert not t.overlap(b),(n,label)
   return 1
  return 0
 for o in s.objects:
  if o.type!='MESH' or o.name==GROUND or o.name.startswith(PREFIX)or o.hide_render or o.hide_viewport or o.hide_get():continue
  if near([o.matrix_world@Vector(v)for v in o.bound_box]):count+=one(o.evaluated_get(d),o.matrix_world,o.name)
 for i in d.object_instances:
  if i.is_instance and not i.object.name.startswith(PREFIX):count+=one(i.object,i.matrix_world,i.object.name+' [instance]')
 return count
def check(s,l=None):
 c=bpy.data.collections[COL];assert {o.name for o in c.objects}=={POST,RAIL,WIRE}
 for n,h in json.loads(c['旧签名']).items():assert sig(s.objects[n])==h,n
 bpy.context.view_layer.update();d=bpy.context.evaluated_depsgraph_get()
 assert controls(s,d)==json.loads(c['旧外围控制'])
 for o in c.objects:
  bm=bmesh.new();bm.from_mesh(o.data)
  try:assert all(e.is_manifold for e in bm.edges)and bm.calc_volume(signed=True)>0
  finally:bm.free()
 posts=frames=wires=holes=0
 for x in XS:
  for z in (.45,1.2,2.2,3.1):
   n,_=cast(s,d,p(x,z,.23),(0,-1,0),.46);assert n==POST,(x,z,n);posts+=1
 for a,b in zip(XS,XS[1:]):
  for i in range(1,9):
   x=a+(b-a)*i/9;n,_=cast(s,d,p(x,TOP,.23),(0,-1,0),.46);assert n==RAIL,(x,n);frames+=1
  # Known actual open holes halfway between both diagonal wire families.
  for i in range(2,int((b-a-.09)/STEP)-1,3):
   x=a+.045+(i+.25)*STEP
   for j in (2,7,12,17):
    z=LOW+(j+.5)*STEP
    n,_=cast(s,d,p(x,z,.13),(0,-1,0),.26);assert n not in (POST,RAIL,WIRE),(x,z,n);holes+=1
 for i,(a,b)in enumerate(lines()):
  if i%5:continue
  q=(a+b)*.5
  n,_=cast(s,d,q+Vector((0,.14,0)),(0,-1,0),.28);assert n==WIRE,(tuple(q),n);wires+=1
 return dict(closed_meshes=3,nominal_complete_bays=2,nominal_run_m=XS[-1]-XS[0],nominal_top_m=TOP,original_post_ground=c['原杆底探针'],actual_posts=posts,actual_frames=frames,actual_wire_probes=wires,actual_clear_mesh_holes=holes,old_outside_controls=len(controls(s,d)),old_sensitive_meshes=len(json.loads(c['旧签名'])),old_neighbor_bvh_checks=collision(s,d,c),no_gate_blocked=True)
def apply(s,l=None):
 assert COL not in bpy.data.collections
 bpy.context.view_layer.update();d=bpy.context.evaluated_depsgraph_get();N=ground(s,d)
 old={}
 for o in s.objects:
  if o.type=='MESH' and (o.name.startswith(('金石坪','东段展位','东场北','摇篮路东段'))or o.name==GROUND or near([o.matrix_world@Vector(v)for v in o.bound_box],1.)):old[o.name]=sig(o)
 cont=controls(s,d);c=bpy.data.collections.new(COL);s.collection.children.link(c);c['旧签名']=json.dumps(old,ensure_ascii=False);c['旧外围控制']=json.dumps(cont,ensure_ascii=False);c['原杆底探针']=N;c['证据']=SRC
 steel=material(PREFIX+'墨绿钢架',(.035,.061,.035));wire=material(PREFIX+'暗绿钢网',(.044,.073,.044))
 v=[];f=[]
 for x in XS:rod(v,f,p(x,BOT),p(x,TOP+.02),.035)
 mesh(c,POST,v,f,steel)
 v=[];f=[]
 for a,b in zip(XS,XS[1:]):rod(v,f,p(a,TOP),p(b,TOP),.024)
 mesh(c,RAIL,v,f,steel)
 v=[];f=[]
 for a,b in lines():rod(v,f,a,b,.0027,6)
 mesh(c,WIRE,v,f,wire);bpy.context.view_layer.update();return check(s,l)
