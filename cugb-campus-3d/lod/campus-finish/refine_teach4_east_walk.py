"""Continue the photographed B029 eastern walk from the actual short apron to the old north road."""
import bpy,bmesh,hashlib,math
from mathutils import Vector
from functools import lru_cache
COL='教4东侧 · 实景连续灰砖步道'
PAVE='教4东侧 · 连续灰砖步道'
SUP='教4东侧 · 原短坪补足下承托'
OLD='教4东 · 近角铺地连接'
JOINT='教4东 · 近角铺地砖缝'
ROAD='residential · w437731461'
BASE='B029 · 教4楼 · w381398540'
GROUND='OSM 校园地表'
ANCHORS=(OLD,JOINT,ROAD,BASE,GROUND,'自然分枝树干','分段绿篱（非逐株定位）','摇篮路东段 · 东段连续沥青双向轴','教4临路东端 · 炭灰石基','教4临路东端 · 红砖主体面')
ORIGIN=Vector((365.698,147.728,0));V=(Vector((365.267,168.021,0))-ORIGIN).normalized();N=V.cross(Vector((0,0,1)))
def sig(o):
 return hashlib.sha256(repr(([tuple(v.co)for v in o.data.vertices],[(tuple(p.vertices),p.material_index)for p in o.data.polygons],tuple(m.name for m in o.data.materials),tuple(tuple(r)for r in o.matrix_world),o.hide_render,o.hide_viewport)).encode()).hexdigest()
def xyz(u,d,z):return ORIGIN+V*u+N*d+Vector((0,0,z))
def bounds(s):
 o=s.objects[OLD];q=[o.matrix_world@v.co-ORIGIN for v in o.data.vertices]
 a,b=min(p.dot(V)for p in q),max(p.dot(V)for p in q);c,d=min(p.dot(N)for p in q),max(p.dot(N)for p in q);lo,hi=min(p.z for p in q),max(p.z for p in q)
 assert abs(a)<.0001 and abs(b-5.46)<.0001 and abs(c-.295)<.0001 and abs(d-2.485)<.0001 and abs(lo-.0985)<.0001 and abs(hi-.1535)<.0001,(a,b,c,d,lo,hi)
 return a,b,c,d,lo,hi
@lru_cache(maxsize=256)
def road_u(s,d):
 o=s.objects[ROAD];q=[o.matrix_world@v.co-ORIGIN for v in o.data.vertices];xy=[(p.dot(V),p.dot(N))for p in q];us=[]
 for f in o.data.polygons:
  p=[xy[i]for i in f.vertices]
  for a,b in zip(p,p[1:]+p[:1]):
   if min(a[1],b[1])<=d<max(a[1],b[1]):us.append(a[0]+(b[0]-a[0])*(d-a[1])/(b[1]-a[1]))
 assert us and 19.<min(us)<19.4,(d,us)
 return min(us)
def road_z(s):
 o=s.objects[ROAD];z=[(o.matrix_world@v.co).z for v in o.data.vertices];assert max(z)-min(z)<.0001 and abs(z[0]-.05136)<.0002;return z[0]
def read(s,dg,u,d,z=.75,distance=.95):
 q=xyz(u,d,z);h,p,_,_,o,_=s.ray_cast(dg,q,Vector((0,0,-1)),distance=distance);assert h,(u,d,z);return o.name,p.z
def grade(u,ue,hi,rz):return rz+(hi-rz)*min(1,max(0,(ue-u)/.55))
def grid(s):
 a,b,c,d,lo,hi=bounds(s)
 for i in range(145):
  t=(i+.5)/145
  for j in range(13):
   dd=c+(d-c)*(j+.5)/13;ue=road_u(s,dd);u=b+(ue-b)*t
   yield u,dd
def support_grid(s):
 a,b,c,d,lo,hi=bounds(s)
 for i in range(32):
  u=a+(b-a)*(i+.5)/32
  for j in range(9):yield u,c+(d-c)*(j+.5)/9
def brick_material(old):
 m=old.copy();m.name='教4东侧 · 同灰砖交错纹';m.use_nodes=True
 n=m.node_tree.nodes;l=m.node_tree.links;bs=next(p for p in n if p.type=='BSDF_PRINCIPLED');inp=bs.inputs['Base Color'];mix=n.new('ShaderNodeMixRGB');mix.blend_type='MIX';mix.inputs[2].default_value=(.20,.21,.20,1)
 if inp.is_linked:
  link=inp.links[0];src=link.from_socket;l.remove(link);l.new(src,mix.inputs[1])
 else:mix.inputs[1].default_value=inp.default_value
 brick=n.new('ShaderNodeTexBrick');brick.offset=.5;brick.inputs['Scale'].default_value=1;brick.inputs['Brick Width'].default_value=.22;brick.inputs['Row Height'].default_value=.11;brick.inputs['Mortar Size'].default_value=.002
 g=n.new('ShaderNodeNewGeometry');l.new(g.outputs['Position'],brick.inputs['Vector']);l.new(brick.outputs['Fac'],mix.inputs[0]);l.new(mix.outputs[0],inp)
 return m
def make(c,name,verts,faces,mats,ids):
 me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update();assert not me.validate()
 for m in mats:me.materials.append(m)
 for p,i in zip(me.polygons,ids):p.material_index=i
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));assert all(e.is_manifold for e in bm.edges)and bm.calc_volume(signed=True)>0;bm.to_mesh(me);bm.free()
 o=bpy.data.objects.new(name,me);c.objects.link(o);return o
def create(s,c):
 a,b,d0,d1,lo,hi=bounds(s);rz=road_z(s);old=s.objects[OLD].data.materials[0];brick=brick_material(old)
 curb=bpy.data.materials.new('教4东灰砖 · 浅石边');curb.diffuse_color=(.47,.48,.45,1);curb.roughness=.9
 # Match original width exactly; the last .55m grades to the actual north road boundary.
 ds=(d0,d1-.12,d1);end=[road_u(s,d)for d in ds];ts=[0.,1.]+[i/146 for i in range(1,146)]
 # Add every grade breakpoint per transverse station; top triangles remain within the analytic 0.55m blend.
 ts+= [(e-b-.55)/(e-b)for e in end];ts=sorted(set(round(t,9)for t in ts))
 v=[];f=[];ids=[]
 for t in ts:
  us=[b+(e-b)*t for e in end]
  v.extend(tuple(xyz(u,d,-.021))for u,d in zip(us,ds));v.extend(tuple(xyz(u,d,grade(u,e,hi,rz)))for u,d,e in zip(us,ds,end))
 def face(q,m=0):f.append(q);ids.append(m)
 for j in range(len(ts)-1):
  a0=6*j;b0=a0+6
  for i in range(2):
   face((a0+i,b0+i,b0+i+1,a0+i+1));face((a0+i+3,a0+i+4,b0+i+4),i);face((a0+i+3,b0+i+4,b0+i+3),i)
  face((a0,a0+3,b0+3,b0));face((a0+2,b0+2,b0+5,a0+5),1)
 for a0,rev in ((0,False),((len(ts)-1)*6,True)):
  for i in range(2):
   q=(a0+i,a0+i+1,a0+i+4,a0+i+3);face(tuple(reversed(q))if rev else q,i)
 p=make(c,PAVE,v,f,[brick,curb],ids);p['依据']='2022正式竣工209132及2023独立040/b，旧短坪沿原东短面连续至既有北路。'
 # Existing near-corner apron visibly floated 118.5 mm above the actual ground. Add ONLY its underside support.
 vs=[tuple(xyz(u,d,z))for z in(-.021,lo)for u,d in((a,d0),(b,d0),(b,d1),(a,d1))]
 fs=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
 sup=make(c,SUP,vs,fs,[old],[0]*6);sup['依据']='原短坪底界实测Z=.0985，真实原底面Z=-.02；支承填实原空隙，不修改原对象。'
 return p,sup
def apply(s):
 road_u.cache_clear();assert not bpy.data.collections.get(COL);_={n:sig(s.objects[n])for n in ANCHORS};dg=bpy.context.evaluated_depsgraph_get();n=0;m=0
 for u,d in grid(s):
  name,z=read(s,dg,u,d);assert name==GROUND and abs(z+.02)<.001,(u,d,name,z);n+=1
 for u,d in support_grid(s):
  name,z=read(s,dg,u,d,.08,.25);assert name==GROUND and abs(z+.02)<.001,(u,d,name,z);m+=1
 c=bpy.data.collections.new(COL);s.collection.children.link(c);create(s,c)
 for k,h in _.items():c['原签名:'+k]=h
 c['原新道裸底点数']=n;c['原短坪下裸底点数']=m
 bpy.context.view_layer.update();return check(s)
def check(s):
 road_u.cache_clear();c=bpy.data.collections[COL];p=c.objects[PAVE];sup=c.objects[SUP];assert len(c.objects)==2
 for n in ANCHORS:assert sig(s.objects[n])==c['原签名:'+n],n
 vol={}
 for o in (p,sup):
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges)and bm.calc_volume(signed=True)>0;vol[o.name]=round(bm.calc_volume(signed=True),5);bm.free()
 dg=bpy.context.evaluated_depsgraph_get();a,b,d0,d1,lo,hi=bounds(s);rz=road_z(s);n=m=0
 for u,d in grid(s):
  name,z=read(s,dg,u,d);assert name==PAVE and abs(z-grade(u,road_u(s,d),hi,rz))<.0015,(u,d,name,z);n+=1
 for u,d in support_grid(s):
  name,z=read(s,dg,u,d);assert name in(OLD,JOINT)and abs(z-hi)<.004,(u,d,name,z)
  # The old ground plane lies inside the fill at Z=-.020; scene downward ray would hit it first.
  # Use the actual support object's mesh, in its own world-aligned coordinates, from the interior.
  for direction,z0 in ((Vector((0,0,1)),lo),(Vector((0,0,-1)),-.021)):
   hit,pos,_,_=sup.ray_cast(xyz(u,d,.08),direction,distance=.20);assert hit and abs(pos.z-z0)<.0001,(u,d,pos,z0)
  m+=3
 # Both directions at interfaces and negative controls strictly retain previous road/ground.
 seam=outside=0
 for j in range(24):
  d=d0+(d1-d0)*(j+.5)/24;ue=road_u(s,d)
  for u,expect,z0 in ((b-.015,OLD,hi),(b+.015,PAVE,hi),(ue-.015,PAVE,grade(ue-.015,ue,hi,rz)),(ue+.015,ROAD,rz)):
   name,z=read(s,dg,u,d);assert name==expect and abs(z-z0)<.002,(u,d,name,z);seam+=1
 for j in range(28):
  u=b+(road_u(s,(d0+d1)/2)-b)*(.2+ j*.022)
  for d in (d0-.07,d1+.07):
   name,z=read(s,dg,u,d);assert name==GROUND and abs(z+.02)<.001,(u,d,name,z);outside+=1
 # New mesh uses the real old apron bounds and exact matching north road polygon points.
 length=(road_u(s,d0)+road_u(s,d1))/2-b;area=length*(d1-d0)
 return {'closed_meshes':2,'new_walk_m2':round(area,3),'walk_length_m':round(length,3),'walk_width_m':round(d1-d0,3),'old_apron_supported_m2':round((b-a)*(d1-d0),3),'volumes_m3':vol,'old_signatures':len(ANCHORS),'new_ground_before':c['原新道裸底点数'],'old_underlay_before':c['原短坪下裸底点数'],'new_walk_checks':n,'old_apron_checks':m,'interface_checks':seam,'outside_controls':outside}
