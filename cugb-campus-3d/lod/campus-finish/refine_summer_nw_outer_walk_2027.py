"""Conservative outer walkway east of w1046074501, north of Summer Plaza.
Strict 50 micron nominal boundary clearance; no unregistered stair."""
import bpy,bmesh,json,hashlib,struct,math
from array import array
from mathutils import Vector
from mathutils.bvhtree import BVHTree
COL='夏日广场西北 · 北石台外步道接北马路'
NAME='夏广西北接道 · 连续灰石外步面'
BASE='OSM 校园地表'
FOOT='footway · w1046074501'
ROAD='北门接道 · 错缝灰石路面'
FOUND='北门接道 · 连续铺装基层'
FOUND_Z=.05924000218510628
FLOOR='夏日广场 · 连续平面石板与炭灰嵌带'
SRC='校方103/r及2026-12-01材料节实照显示两低石池之间开口；Esri Wayback 41468、49999裸露灰硬地支持外接面。保守估配，仅补原步道东侧，不建未证西北阶。'
W0=(-38.617000579833984,225.83399963378906)
W1=(-39.18600082397461,238.89100646972656)
# Readback exact native continuous ground foundation south edge.
NX0,NY0=-40.349998474121094,231.4199981689453
NX1,NY1=-33.29999923706055,231.64999389648438
K=(NY1-NY0)/(NX1-NX0)
SEAM_CLEAR=.00005
E=-36.4
S=226.25
Z0=.04535999894142151
Z1=.059870004653930664
BOTTOM=-.020
def west(y):return W0[0]+(W1[0]-W0[0])*(y-W0[1])/(W1[1]-W0[1])+SEAM_CLEAR
def north(x):return NY0+(x-NX0)*K-SEAM_CLEAR
def corners():
 y=231.5
 for _ in range(10):y=north(west(y))
 return ((west(S),S),(E,S),(E,north(E)),(west(y),y))
def xyz(u,t):
 a,b,c,d=corners();x=(a[0]*(1-u)+b[0]*u)*(1-t)+(d[0]*(1-u)+c[0]*u)*t
 y=(a[1]*(1-u)+b[1]*u)*(1-t)+(d[1]*(1-u)+c[1]*u)*t
 # The mapped footway and north road differ 14.51mm; keep the original
 # footway datum except for the conservative short northward blend.
 q=max(0.,min(1.,(t-.9)/.1))
 return x,y,Z0+(Z1-Z0)*q
def rays():
 for i in range(12):
  for j in range(28):yield (i+.5)/12,(j+.5)/28
def cast(s,d,x,y,z=.3):
 h,p,_,_,o,_=s.ray_cast(d,Vector((x,y,z)),Vector((0,0,-1)),distance=z+.12)
 assert h,(x,y);return o.name,p.z
def sig(o):
 h=hashlib.sha256()
 h.update(repr((o.name,o.type,tuple(tuple(r) for r in o.matrix_world),o.parent.name if o.parent else None,tuple(sorted(c.name for c in o.users_collection)),o.hide_viewport,o.hide_render)).encode())
 for seq,attr,dtype,n in ((o.data.vertices,'co','f',3),(o.data.edges,'vertices','i',2),(o.data.loops,'vertex_index','i',1),(o.data.polygons,'loop_total','i',1),(o.data.polygons,'material_index','i',1)):
  a=array(dtype,[0])*(len(seq)*n);seq.foreach_get(attr,a);h.update(len(seq).to_bytes(8,'little'));h.update(a)
 h.update(repr(tuple(m.name if m else None for m in o.data.materials)).encode());return h.hexdigest()
def protected(s):
 names=[]
 for o in s.objects:
  if o.type!='MESH' or o.name==NAME:continue
  if o.name in (FOOT,ROAD,FLOOR,BASE) or o.name.startswith(('夏日广场西石池','夏广','夏日广场北石台','北门接道','B036北门')):
   names.append(o.name);continue
  pts=[o.matrix_world@Vector(q) for q in o.bound_box]
  if min(q.x for q in pts)<-33 and max(q.x for q in pts)>-42 and min(q.y for q in pts)<233 and max(q.y for q in pts)>223:names.append(o.name)
 return names
def surface_mat():
 m=bpy.data.materials.new(NAME+' · 错缝灰石');m.use_nodes=True;m.diffuse_color=(.54,.54,.51,1)
 n=m.node_tree.nodes;l=m.node_tree.links;p=n.get('Principled BSDF');p.inputs['Roughness'].default_value=.88
 geo=n.new('ShaderNodeNewGeometry');br=n.new('ShaderNodeTexBrick');br.offset=.5;br.inputs['Scale'].default_value=1.;br.inputs['Brick Width'].default_value=.65;br.inputs['Row Height'].default_value=.38;br.inputs['Mortar Size'].default_value=.0025;br.inputs['Mortar Smooth'].default_value=.001
 br.inputs['Color1'].default_value=(.44,.44,.42,1);br.inputs['Color2'].default_value=(.63,.62,.57,1);br.inputs['Mortar'].default_value=(.28,.28,.27,1)
 l.new(geo.outputs['Position'],br.inputs['Vector']);l.new(br.outputs['Color'],p.inputs['Base Color']);return m
def emit(c):
 nx,ny=6,50;w=nx+1;N=w*(ny+1)
 vs=[(x,y,z if side else BOTTOM)for side in (0,1)for j in range(ny+1)for i in range(nx+1)for x,y,z in (xyz(i/nx,j/ny),)]
 faces=[]
 for j in range(ny):
  for i in range(nx):
   k=j*w+i;faces.extend(((k,k+w,k+w+1,k+1),(N+k,N+k+1,N+k+w+1,N+k+w)))
  k=j*w;faces.extend(((k,k+N,k+w+N,k+w),(k+nx,k+nx+w,k+nx+w+N,k+nx+N)))
 for i in range(nx):
  k=ny*w+i;faces.extend(((i,i+1,i+1+N,i+N),(k,k+N,k+1+N,k+1)))
 me=bpy.data.meshes.new(NAME);me.from_pydata(vs,[],faces);me.update();bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
 try:assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0;bm.to_mesh(me)
 finally:bm.free()
 o=bpy.data.objects.new(NAME,me);c.objects.link(o);me.materials.append(surface_mat());o['依据']=SRC;return o
def old_control_points():
 for j in range(20):
  t=.05+.90*j/19;x,y,z=xyz(0,t);yield x-.025,y
 for i in range(13):
  u=.04+.92*i/12;x,y,z=xyz(u,1);yield x,y+.025
 for i in range(7):
  x,y,z=xyz((i+.5)/7,0);yield x,y-.06
 for j in range(7):
  x,y,z=xyz(1,(j+.5)/7);yield x+.06,y
def old_controls(s,d):
 return [[n,round(z,6)] for x,y in old_control_points() for n,z in (cast(s,d,x,y),)]
def controls(s,d):
 # Physical probes on both sides of old footway and north road boundaries,
 # in the actual region, plus untouched southern non-step gap/eastern edge.
 r=0
 for j in range(20):
  t=.05+.90*j/19;x,y,z=xyz(0,t)
  n,h=cast(s,d,x-.025,y);assert n==FOOT and abs(h-Z0)<.0003,(x,y,n,h);r+=1
  n,h=cast(s,d,x+.025,y);assert n==NAME and abs(h-z)<.0003,(x,y,n,h,z);r+=1
 for i in range(13):
  u=.04+.92*i/12;x,y,z=xyz(u,1)
  n,h=cast(s,d,x,y+.025);assert n in (ROAD,FOUND) and abs(h-(Z1 if n==ROAD else FOUND_Z))<.0003,(x,y,n,h);r+=1
  n,h=cast(s,d,x,y-.025);assert n==NAME and abs(h-z)<.001,(x,y,n,h);r+=1
 for i in range(7):
  x,y,z=xyz((i+.5)/7,0)
  n,h=cast(s,d,x,y-.06);assert n!=NAME;r+=1
 for j in range(7):
  x,y,z=xyz(1,(j+.5)/7)
  n,h=cast(s,d,x+.06,y);assert n!=NAME;r+=1
 assert old_controls(s,d)==json.loads(s.collection.children[COL]['原接缝外缘探针'])
 return r
def nonoverlap(s,d,new):
 # Adjacent surfaces share an intended exact plan edge; ground supports all.
 # All other evaluated physical meshes/instances in the local envelope
 # must have no triangle intersections with the real new closed mesh.
 tree=BVHTree.FromPolygons([new.matrix_world@v.co for v in new.data.vertices],[tuple(p.vertices) for p in new.data.polygons])
 lo=(-39.0,S-.001,BOTTOM-.001);hi=(E+.001,north(E)+.001,Z1+.001)
 def near(q):
  return all(max(v[i] for v in q)>=lo[i] and min(v[i] for v in q)<=hi[i] for i in range(3))
 def check_one(obj,mat,label):
  if obj.type!='MESH' or not obj.data.polygons or not near([mat@Vector(v) for v in obj.bound_box]):return 0
  v=[mat@q.co for q in obj.data.vertices];idx={};vs=[];fs=[]
  for p in obj.data.polygons:
   if not near([v[i] for i in p.vertices]):continue
   f=[]
   for i in p.vertices:
    if i not in idx:idx[i]=len(vs);vs.append(v[i])
    f.append(idx[i])
   fs.append(f)
  if fs:
   t=BVHTree.FromPolygons(vs,fs);assert not tree.overlap(t),(NAME,label)
   return 1
  return 0
 k=0
 for obj in s.objects:
  if obj.name in (NAME,BASE,FOOT,ROAD) or obj.hide_render or obj.hide_viewport or obj.hide_get() or obj.type!='MESH':continue
  if not near([obj.matrix_world@Vector(v) for v in obj.bound_box]):continue
  e=obj.evaluated_get(d);k+=check_one(e,obj.matrix_world,obj.name)
 for i in d.object_instances:
  if i.is_instance and i.object.name not in (NAME,BASE,FOOT,ROAD):k+=check_one(i.object,i.matrix_world,i.object.name+' [instance]')
 return k
def check(s):
 c=s.collection.children[COL];assert len(c.objects)==1;o=c.objects[NAME]
 assert not o.hide_render and not o.hide_viewport
 for n,v in json.loads(c['旧签名']).items():assert sig(s.objects[n])==v,n
 bpy.context.window.scene=s;bpy.context.view_layer.update();d=bpy.context.evaluated_depsgraph_get()
 bm=bmesh.new();bm.from_mesh(o.data)
 try:assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0
 finally:bm.free()
 n=0
 for u,t in rays():
  x,y,z=xyz(u,t);a,b=cast(s,d,x,y);assert a==NAME and abs(b-z)<.0006,(x,y,a,b,z);n+=1
 # No positive-area overlap into retained footway or road plan. Every
 # vertex lies strictly inside or on their exact old boundaries.
 for v in o.data.vertices:
  x,y,z=o.matrix_world@v.co
  assert x>=west(y)-.00005 and y<=north(x)+.00005
 cpoly=corners();area=abs(sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(cpoly,cpoly[1:]+cpoly[:1])))/2
 return dict(editable_closed_meshes=1,old_signatures=len(json.loads(c['旧签名'])),nonoverlap_bvh_local_checks=nonoverlap(s,d,o),original_bare_probes=c['旧裸地'],actual_surface_probes=n,actual_seam_and_outside_controls=controls(s,d),nominal_area_m2=round(area,3),edge_model_clearance_m=SEAM_CLEAR,unverified_stair_not_built=True)
def apply(s):
 assert COL not in bpy.data.collections
 bpy.context.window.scene=s;bpy.context.view_layer.update();d=bpy.context.evaluated_depsgraph_get()
 n=0
 for u,t in rays():
  x,y,_=xyz(u,t);a,b=cast(s,d,x,y);assert a==BASE and abs(b-BOTTOM)<.0003,(x,y,a,b);n+=1
 old={n:sig(s.objects[n]) for n in protected(s)}
 snapshot=old_controls(s,d)
 c=bpy.data.collections.new(COL);s.collection.children.link(c);c['依据']=SRC;c['旧签名']=json.dumps(old,ensure_ascii=False);c['旧裸地']=n;c['原接缝外缘探针']=json.dumps(snapshot,ensure_ascii=False)
 emit(c);bpy.context.view_layer.update();return check(s)
