"""2027-01-02 DRAFT: 16m north basketball low brick planting edge.
No fence, no gate, no speculative extension. See evidence 797dd952724a27e5711486e1349628270a1f6ce2."""
import bpy,bmesh,json,hashlib,random,math
from array import array
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P='东场北缘植床 · '
COL='东场北篮球 · 047-046实景低红砖与绿篱内核'
GROUND='OSM 校园地表'
COURT='东场北 · 原范围砖红及十绿面'
BRICK=P+'连续低红砖缘'
SOIL=P+'连续低植土'
CORE=P+'低修剪绿篱体'
LEAVES=P+'绿篱表层叶片示意'
SRC='2023校方独立球场站69255120/b,r及北侧046/f、047/f,l、045/f交叉证实；保守16m局部，已避入场缺口。尺寸与叶簇仅视觉估配。无围网。'
X0,X1=298.,314.
D0,D1,D2=.10,.31,1.18
BOT=-.020;TOP=.40;ST=.275
def edge(x):return 108.841+(111.64-108.841)*(x-274.22)/(369.122-274.22)
def p(x,d,z):return x,edge(x)+d,z
def pts():
 for i in range(48):
  for j in range(8):yield X0+(X1-X0)*(i+.5)/48,D0+(D2-D0)*(j+.5)/8
def sig(o):
 h=hashlib.sha256();h.update(repr((o.name,o.type,tuple(tuple(r)for r in o.matrix_world),o.parent.name if o.parent else None,tuple(sorted(c.name for c in o.users_collection)),o.hide_viewport,o.hide_render)).encode())
 for seq,attr,dtype,k in ((o.data.vertices,'co','f',3),(o.data.edges,'vertices','i',2),(o.data.loops,'vertex_index','i',1),(o.data.polygons,'loop_total','i',1),(o.data.polygons,'material_index','i',1)):
  a=array(dtype,[0])*(len(seq)*k);seq.foreach_get(attr,a);h.update(len(seq).to_bytes(8,'little'));h.update(a)
 h.update(repr(tuple(m.name if m else None for m in o.data.materials)).encode());return h.hexdigest()
def cast(s,d,x,y,z=1.05):
 h,q,_,_,o,_=s.ray_cast(d,Vector((x,y,z)),Vector((0,0,-1)),distance=z+.08);assert h,(x,y);return o.name,q.z
def solid(c,n,vs,fs,m):
 me=bpy.data.meshes.new(n);me.from_pydata(vs,[],fs);me.update();bm=bmesh.new();bm.from_mesh(me)
 try:bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0;bm.to_mesh(me)
 finally:bm.free()
 o=bpy.data.objects.new(n,me);c.objects.link(o);me.materials.append(m);o['依据']=SRC;return o
def strip(c,n,d0,d1,z0,z1,m):
 vs=[p(x,d,z)for z in (z0,z1)for x,d in ((X0,d0),(X1,d0),(X1,d1),(X0,d1))]
 return solid(c,n,vs,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
def mat(n,a,b,brick=False):
 m=bpy.data.materials.new(n);m.use_nodes=True;m.diffuse_color=(*a,1);nodes=m.node_tree.nodes;links=m.node_tree.links;q=nodes.get('Principled BSDF');q.inputs['Roughness'].default_value=.91
 geo=nodes.new('ShaderNodeNewGeometry')
 if brick:
  sp=nodes.new('ShaderNodeSeparateXYZ');cc=nodes.new('ShaderNodeCombineXYZ');links.new(geo.outputs['Position'],sp.inputs[0]);links.new(sp.outputs['X'],cc.inputs['X']);links.new(sp.outputs['Z'],cc.inputs['Y'])
  t=nodes.new('ShaderNodeTexBrick');t.offset=.5;t.inputs['Scale'].default_value=1;t.inputs['Brick Width'].default_value=.24;t.inputs['Row Height'].default_value=.075;t.inputs['Mortar Size'].default_value=.003;t.inputs['Mortar Smooth'].default_value=.001;t.inputs['Color1'].default_value=(*a,1);t.inputs['Color2'].default_value=(*b,1);t.inputs['Mortar'].default_value=(.29,.24,.19,1);links.new(cc.outputs[0],t.inputs['Vector']);links.new(t.outputs['Color'],q.inputs['Base Color'])
 else:
  t=nodes.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=14;links.new(geo.outputs['Position'],t.inputs['Vector']);r=nodes.new('ShaderNodeValToRGB');r.color_ramp.elements[0].color=(*a,1);r.color_ramp.elements[1].color=(*b,1);links.new(t.outputs['Fac'],r.inputs['Fac']);links.new(r.outputs['Color'],q.inputs['Base Color'])
 return m
def hedge(c,m):
 rng=random.Random(27115);N=64;sec=((.41,ST),(.34,.43),(.36,.68),(.45,.78),(.57,.81),(.86,.81),(.99,.76),(1.08,.68),(1.10,.43),(1.02,ST));vs=[]
 for i in range(N+1):
  x=X0+.12+(X1-X0-.24)*i/N
  for d,z in sec:vs.append(p(x,d+rng.uniform(-.015,.015),z+rng.uniform(-.014,.014)if z>ST else z))
 k=len(sec);fs=[tuple(range(k-1,-1,-1))]
 for i in range(N):
  a=i*k;fs.extend((a+j,a+(j+1)%k,a+(j+1)%k+k,a+j+k)for j in range(k))
 fs.append(tuple(N*k+j for j in range(k)));return solid(c,CORE,vs,fs,m)
def leaf_shell(c,m):
 rng=random.Random(27116);vs=[];fs=[]
 for i in range(560):
  x=rng.uniform(X0+.17,X1-.17);side=i%3
  if side==0:d=rng.uniform(.42,.96);z=rng.uniform(.777,.838)
  elif side==1:d=rng.uniform(.335,.385);z=rng.uniform(.46,.69)
  else:d=rng.uniform(1.045,1.10);z=rng.uniform(.46,.69)
  theta=rng.uniform(0,math.tau);length=rng.uniform(.024,.052);width=rng.uniform(.012,.026);u=Vector((math.cos(theta),math.sin(theta),rng.uniform(-.5,.5))).normalized();v=u.cross(Vector((0,0,1))).normalized();t=u.cross(v);q=Vector(p(x,d,z));off=len(vs)
  vs.extend(tuple(q+u*(length*math.cos(j*math.tau/6))+v*(width*math.sin(j*math.tau/6)))for j in range(6));vs.extend((tuple(q+t*.006),tuple(q-t*.004)))
  fs.extend((off+j,off+(j+1)%6,off+6)for j in range(6));fs.extend((off+(j+1)%6,off+j,off+7)for j in range(6))
 return solid(c,LEAVES,vs,fs,m)
def protected(s):
 out=[]
 for o in s.objects:
  if o.type!='MESH' or o.name.startswith(P):continue
  q=[o.matrix_world@Vector(v)for v in o.bound_box]
  if (o.name in (GROUND,COURT) or o.name.startswith(('东场北 ·','金石坪标本','东段展位')) or min(v.x for v in q)<315 and max(v.x for v in q)>297 and min(v.y for v in q)<112.7 and max(v.y for v in q)>109):out.append(o.name)
 return out
def tree(o):return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(f.vertices)for f in o.data.polygons])
def old_controls(s,d):
 out=[]
 for i in range(32):
  x=X0+(X1-X0)*(i+.5)/32
  for dy in (-.10,1.40):
   n,z=cast(s,d,x,edge(x)+dy);out.append([n,round(z,6)])
 for x in (297.75,314.25,316.5,318.5,320.0):
  for dy in (.2,.7,1.12):
   n,z=cast(s,d,x,edge(x)+dy);out.append([n,round(z,6)])
 return out
def collision(s,d,c):
 ts={o.name:tree(o)for o in c.objects};lo=(X0-.01,edge(X0)+D0-.01,BOT-.001);hi=(X1+.01,edge(X1)+D2+.01,.9)
 def near(q):return all(max(v[i]for v in q)>=lo[i] and min(v[i]for v in q)<=hi[i]for i in range(3))
 def test_one(o,m,label):
  if o.type!='MESH' or not o.data.polygons or not near([m@Vector(v)for v in o.bound_box]):return 0
  v=[m@q.co for q in o.data.vertices];idx={};vs=[];fs=[]
  for f in o.data.polygons:
   if not near([v[i]for i in f.vertices]):continue
   pp=[]
   for i in f.vertices:
    if i not in idx:idx[i]=len(vs);vs.append(v[i])
    pp.append(idx[i])
   fs.append(pp)
  if fs:
   b=BVHTree.FromPolygons(vs,fs)
   for n,t in ts.items():assert not t.overlap(b),(n,label)
   return 1
  return 0
 n=0
 for o in s.objects:
  if o.type!='MESH' or o.name.startswith(P)or o.name==GROUND or o.hide_render or o.hide_viewport or o.hide_get():continue
  if near([o.matrix_world@Vector(v)for v in o.bound_box]):n+=test_one(o.evaluated_get(d),o.matrix_world,o.name)
 for i in d.object_instances:
  if i.is_instance and not i.object.name.startswith(P):n+=test_one(i.object,i.matrix_world,i.object.name+' [instance]')
 return n
def check(s):
 c=s.collection.children[COL];assert {o.name for o in c.objects}=={BRICK,SOIL,CORE,LEAVES}
 for n,v in json.loads(c['旧签名']).items():assert sig(s.objects[n])==v,n
 bpy.context.window.scene=s;bpy.context.view_layer.update();d=bpy.context.evaluated_depsgraph_get();ts={o.name:tree(o)for o in c.objects};actual=direct=0
 for x,dy in pts():
  y=edge(x)+dy;n,z=cast(s,d,x,y);assert n.startswith(P),(x,dy,n,z);actual+=1;target=BRICK if dy<D1 else SOIL
  q,_,_,_=ts[target].ray_cast(Vector((x,y,1.1)),Vector((0,0,-1)),1.2);assert q and abs(q.z-(TOP if target==BRICK else ST))<.0003,(x,dy,target,q);direct+=1
 assert old_controls(s,d)==json.loads(c['原外缘门洞探针'])
 for o in c.objects:
  bm=bmesh.new();bm.from_mesh(o.data)
  try:assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0
  finally:bm.free()
 return dict(editable_closed_meshes=4,old_protected_meshes=len(json.loads(c['旧签名'])),original_ground_probes=c['原裸地'],surface_probes=actual,component_top_probes=direct,old_outside_and_entry_controls=79,old_local_bvh_checks=collision(s,d,c),nominal_run_m=16.,nominal_soil_area_m2=round((X1-X0)*(D2-D1),3),no_mesh_fence=True)
def apply(s):
 assert COL not in bpy.data.collections
 bpy.context.window.scene=s;bpy.context.view_layer.update();d=bpy.context.evaluated_depsgraph_get();n=0
 for x,dy in pts():
  name,z=cast(s,d,x,edge(x)+dy);assert name==GROUND and abs(z-BOT)<.0003,(x,dy,name,z);n+=1
 old={n:sig(s.objects[n])for n in protected(s)};snapshot=old_controls(s,d)
 c=bpy.data.collections.new(COL);s.collection.children.link(c);c['依据']=SRC;c['旧签名']=json.dumps(old,ensure_ascii=False);c['原外缘门洞探针']=json.dumps(snapshot,ensure_ascii=False);c['原裸地']=n
 strip(c,BRICK,D0,D1,BOT,TOP,mat(BRICK,(.32,.105,.055),(.44,.17,.105),True));strip(c,SOIL,D1,D2,BOT,ST,mat(SOIL,(.13,.16,.055),(.28,.31,.12)))
 hedge(c,mat(CORE,(.053,.135,.026),(.15,.29,.055)));leaf_shell(c,mat(LEAVES,(.08,.21,.045),(.27,.40,.102)))
 bpy.context.view_layer.update();return check(s)
