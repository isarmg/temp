"""UNVALIDATED DRAFT: Jinshiping east footway core. Real fixture and pinned cold readback required before promotion."""
import bpy,bmesh,json,hashlib
from array import array
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_yaolan_east_road import edge,ROAD
COL='金石坪 · 044至042实景东段人行道内核2027'
NAME='金石坪东段 · 连续灰砖步行内带'
GROUND='OSM 校园地表'
A,B=340.,361.5
D0,D1=1.85,3.25
BOT,TOP=-.020,.067
SRC='独立042/043/044官方全景、34007/41468/49999航片定位；证据blob d9266f3c6a6aed2df039803a26521e0c7899a03e；不猜外缘、树穴或球场门洞。'
def poly(l):return next(o['polygon'][0] for o in l['road_surfaces'] if o['key']==ROAD and o['name']=='摇篮路')
def p(l,x,d,z):return x,edge(poly(l),-1,x)-d,z
def pts(l):
 for i in range(90):
  x=A+(B-A)*(i+.5)/90
  for j in range(8):yield p(l,x,D0+(D1-D0)*(j+.5)/8,TOP)
def sig(o):
 h=hashlib.sha256(repr((o.name,o.type,tuple(tuple(r)for r in o.matrix_world),o.parent.name if o.parent else None,tuple(sorted(c.name for c in o.users_collection)),o.hide_render,o.hide_viewport,tuple((m.name,m.type,m.show_render,m.show_viewport)for m in o.modifiers))).encode())
 if o.type=='MESH':
  for seq,k,dt,n in ((o.data.vertices,'co','f',3),(o.data.edges,'vertices','i',2),(o.data.loops,'vertex_index','i',1),(o.data.polygons,'loop_total','i',1),(o.data.polygons,'material_index','i',1)):
   a=array(dt,[0])*(len(seq)*n);seq.foreach_get(k,a);h.update(len(seq).to_bytes(8,'little'));h.update(a)
  h.update(repr(tuple(m.name if m else None for m in o.data.materials)).encode())
 return h.hexdigest()
def cast(s,d,x,y):
 h,q,_,_,o,_=s.ray_cast(d,Vector((x,y,.65)),Vector((0,0,-1)),distance=.76);assert h,(x,y)
 return o.name,round(q.z,6)
def controls(s,d,l):
 out=[]
 for i in range(45):
  x=A+(B-A)*(i+.5)/45
  for off in (-.35,.075,.25,.75,3.55,4.1):out.append(list(cast(s,d,*p(l,x,off,TOP)[:2])))
 for x in (A-.1,B+.1,323.94,317.5,320.,337.71,364.12):
  for off in (1.4,2.25,3.1):out.append(list(cast(s,d,*p(l,x,off,TOP)[:2])))
 return out
def near(l,q,margin=.0):
 lo=(A-margin,min(p(l,x,D1,BOT)[1]for x in(A,B))-margin,BOT-.001)
 hi=(B+margin,max(p(l,x,D0,TOP)[1]for x in(A,B))+margin,TOP+.001)
 return all(max(v[i]for v in q)>=lo[i] and min(v[i]for v in q)<=hi[i]for i in range(3))
def tree(o,m):return BVHTree.FromPolygons([m@v.co for v in o.data.vertices],[tuple(f.vertices)for f in o.data.polygons])
def collide(s,d,l,new):
 bt=tree(new,new.matrix_world);count=0
 def test(o,m,label):
  if o.type!='MESH' or not o.data.polygons or not near(l,[m@Vector(v)for v in o.bound_box]):return 0
  v=[m@q.co for q in o.data.vertices];vs=[];fs=[];idx={}
  for f in o.data.polygons:
   if not near(l,[v[i]for i in f.vertices]):continue
   face=[]
   for i in f.vertices:
    if i not in idx:idx[i]=len(vs);vs.append(v[i])
    face.append(idx[i])
   fs.append(face)
  if fs:
   b=BVHTree.FromPolygons(vs,fs);assert not bt.overlap(b),(NAME,label);return 1
  return 0
 for o in s.objects:
  if o.name in(NAME,GROUND)or o.type!='MESH' or o.hide_render or o.hide_viewport or o.hide_get():continue
  if near(l,[o.matrix_world@Vector(v)for v in o.bound_box]):count+=test(o.evaluated_get(d),o.matrix_world,o.name)
 for i in d.object_instances:
  if i.is_instance and i.object.name not in(NAME,GROUND):count+=test(i.object,i.matrix_world,i.object.name+' [instance]')
 return count
def material():
 m=bpy.data.materials.new(NAME+' · 程序砖纹');m.use_nodes=True;m.diffuse_color=(.30,.31,.28,1)
 n=m.node_tree.nodes;links=m.node_tree.links;q=n.get('Principled BSDF');q.inputs['Roughness'].default_value=.88
 g=n.new('ShaderNodeNewGeometry');t=n.new('ShaderNodeVectorMath');t.operation='MULTIPLY';t.inputs[1].default_value=(1,1,0);links.new(g.outputs['Position'],t.inputs[0])
 b=n.new('ShaderNodeTexBrick');b.offset=.5;b.inputs['Scale'].default_value=1.;b.inputs['Brick Width'].default_value=.23;b.inputs['Row Height'].default_value=.12;b.inputs['Mortar Size'].default_value=.003;b.inputs['Mortar Smooth'].default_value=.001;b.inputs['Color1'].default_value=(.24,.25,.22,1);b.inputs['Color2'].default_value=(.35,.36,.32,1);b.inputs['Mortar'].default_value=(.20,.21,.19,1)
 links.new(t.outputs[0],b.inputs['Vector']);links.new(b.outputs['Color'],q.inputs['Base Color'])
 k=n.new('ShaderNodeBump');k.inputs['Strength'].default_value=.2;k.inputs['Distance'].default_value=.006;links.new(b.outputs['Fac'],k.inputs['Height']);links.new(k.outputs['Normal'],q.inputs['Normal'])
 return m
def check(s,l):
 c=bpy.data.collections[COL];o=c.objects[NAME];assert len(c.objects)==1
 for n,h in json.loads(c['旧签名']).items():assert sig(s.objects[n])==h,n
 bpy.context.view_layer.update();d=bpy.context.evaluated_depsgraph_get();assert json.loads(c['旧外围控制'])==controls(s,d,l)
 bm=bmesh.new();bm.from_mesh(o.data)
 try:
  assert all(e.is_manifold for e in bm.edges)
  volume=bm.calc_volume(signed=True);assert volume>0
 finally:bm.free()
 t=tree(o,o.matrix_world);N=0
 for x,y,z in pts(l):
  a,h=cast(s,d,x,y);assert a==NAME and abs(h-TOP)<.00025,(x,y,a,h)
  q,_,_,_=t.ray_cast(Vector((x,y,.65)),Vector((0,0,-1)),.8);assert q and abs(q.z-TOP)<.00025
  N+=1
 return dict(editable_closed_meshes=1,old_protected_meshes=len(json.loads(c['旧签名'])),original_ground_probes=c['原裸地'],actual_surface_probes=N,own_bvh_surface_probes=N,old_outside_controls=len(controls(s,d,l)),actual_neighbor_bvh_checks=collide(s,d,l,o),nominal_model_length_m=B-A,nominal_model_core_width_m=D1-D0,nominal_plan_area_m2=(B-A)*(D1-D0),volume_m3=round(volume,5),no_tree_holes_guessed=True)
def apply(s,l):
 assert COL not in bpy.data.collections
 bpy.context.view_layer.update();d=bpy.context.evaluated_depsgraph_get();N=0
 for x,y,_ in pts(l):
  a,h=cast(s,d,x,y);assert a==GROUND and abs(h-BOT)<.00025,(x,y,a,h)
  N+=1
 old={}
 for o in s.objects:
  if o.type=='MESH' and (o.name.startswith(('金石坪','东段展位','东场北','摇篮路东段')) or o.name==GROUND or near(l,[o.matrix_world@Vector(v)for v in o.bound_box],.7)):old[o.name]=sig(o)
 cont=controls(s,d,l)
 c=bpy.data.collections.new(COL);s.collection.children.link(c);c['证据']=SRC;c['旧签名']=json.dumps(old,ensure_ascii=False);c['旧外围控制']=json.dumps(cont,ensure_ascii=False);c['原裸地']=N
 xs=[A+(B-A)*i/90 for i in range(91)];vs=[p(l,x,d,z)for x in xs for d,z in ((D0,BOT),(D1,BOT),(D1,TOP),(D0,TOP))];fs=[(3,2,1,0)]
 for i in range(90):
  a=i*4;fs.extend((a+j,a+(j+1)%4,a+4+(j+1)%4,a+4+j)for j in range(4))
 fs.append(tuple(360+j for j in range(4)));me=bpy.data.meshes.new(NAME);me.from_pydata(vs,[],fs);me.update();bm=bmesh.new();bm.from_mesh(me)
 try:
  bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0;bm.to_mesh(me)
 finally:bm.free()
 me.materials.append(material());o=bpy.data.objects.new(NAME,me);c.objects.link(o);o['依据']=SRC;bpy.context.view_layer.update()
 return check(s,l)
