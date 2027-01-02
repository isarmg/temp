"""Observed B015 west road grey stone surface; native pavement and all old shader nodes intact."""
import bpy,hashlib,json
from mathutils import Vector
from refine_dorm10_northwest_apron107 import ROAD,ROOT,A,T,N,w,Z,road_limit,bvh,local
from refine_dorm14_south_paving114 import MAT,check as check_old114
from refine_scope_correction import inside
P='学10西北107灰石 · '
OLD='仅已证直路浅灰石板'
MIX=P+'追加局部混合'
S0,S1=1.,26.5
D0,D1=8.0,14.0
ROADZ=.05232
SRC='校方107/f近景与独立106/r、b的同一学10北路连续大块浅灰石板及暖砖前庭，原道路轴与B015西北墙角估配；四期航空影像仅辅助旧路走向，不作现场测绘。'
SIG=P+'原网格签名';GRA=P+'原材质图签名'
def val(q):
 if q is None or isinstance(q,(bool,int,float,str)):return q
 if hasattr(q,'name'):return q.name
 try:return tuple(val(x) for x in q)
 except TypeError:return type(q).__name__
def graph(m,old_output_link=None):
 t=m.node_tree;nodes=[]
 for n in sorted(t.nodes,key=lambda n:n.name):
  if n.name.startswith(P):continue
  attrs=[(k,val(getattr(n,k)))for k in ('operation','data_type','blend_type','noise_dimensions','voronoi_dimensions','feature','distance','offset','offset_frequency','squash','squash_frequency','is_active_output','normalize','distribution','subsurface_method','invert') if hasattr(n,k)]
  sockets=[(i.identifier,val(i.default_value))for i in n.inputs if hasattr(i,'default_value')]
  ramp=None
  if hasattr(n,'color_ramp'):
   r=n.color_ramp;ramp=(r.interpolation,r.color_mode,r.hue_interpolation,[(float(e.position),tuple(e.color))for e in r.elements])
  nodes.append((n.name,n.bl_idname,attrs,sockets,ramp))
 links=[(l.from_node.name,l.from_socket.identifier,l.to_node.name,l.to_socket.identifier)for l in t.links if not(l.from_node.name.startswith(P) or l.to_node.name.startswith(P))]
 if old_output_link is not None:links.append(old_output_link)
 return hashlib.sha256(json.dumps([nodes,sorted(links)],ensure_ascii=False,sort_keys=True).encode()).hexdigest()
def mesh_sig(o):
 h=hashlib.sha256(repr((o.name,tuple(tuple(r)for r in o.matrix_world),tuple(m.name for m in o.data.materials),o.hide_render,o.hide_viewport)).encode())
 for v in o.data.vertices:h.update(repr(tuple(v.co)).encode())
 for f in o.data.polygons:h.update(repr((tuple(f.vertices),f.material_index)).encode())
 return h.hexdigest()
def sockets(scene):
 m=scene.objects[ROAD].data.materials[0];assert m.name==MAT and m.users==1
 t=m.node_tree;old=t.nodes[OLD];out,=[n for n in t.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output]
 assert old.inputs[2].is_linked and old.inputs[1].is_linked and old.inputs[0].is_linked
 return m,old,out,old.inputs[2].links[0].from_socket
def sections(scene):
 o=scene.objects[ROAD];v=[local(o.matrix_world@p.co)for p in o.data.vertices]
 def ends(s):
  ds=[]
  for e in o.data.edges:
   a,b=(v[i]for i in e.vertices)
   if min(a[0],b[0])<=s<max(a[0],b[0]) and abs(a[0]-b[0])>1e-7:
    d=a[1]+(s-a[0])*(b[1]-a[1])/(b[0]-a[0])
    if 7<d<15:ds.append(d)
  assert len(ds)>=2 and abs(min(ds)-(road_limit(scene,s)+.004))<1e-5
  lo,hi=min(ds),max(ds);assert 4.95<hi-lo<5.05 and D0<lo<hi<D1
  return lo,hi
 return ends
def samples(scene):
 es=sections(scene)
 for i in range(51):
  s=S0+(S1-S0)*(i+.5)/51;lo,hi=es(s)
  for j in range(10):
   p=w(s,lo+(hi-lo)*(j+.5)/10,0);assert inside(p);yield p
def raycheck(scene):
 r=scene.objects[ROAD];dg=bpy.context.evaluated_depsgraph_get();t=bvh(r,dg);n=0
 for p in samples(scene):
  p.z=.25;q=t.ray_cast(p,-Z,.4)[0];assert q is not None and abs(q.z-ROADZ)<.0001
  hit,q,_,_,o,_=scene.ray_cast(dg,p,-Z,distance=.4);assert hit and o==r and abs(q.z-ROADZ)<.0001,(p,o.name if hit else None,q)
  n+=1
 return n
def apply(scene):
 r=scene.objects[ROAD];assert r.type=='MESH' and r.visible_get()
 m,old,out,stone=sockets(scene);t=m.node_tree
 assert SIG not in m and GRA not in m and not any(n.name.startswith(P)for n in t.nodes)
 assert out.inputs['Surface'].is_linked and out.inputs['Surface'].links[0].from_node==old
 n=raycheck(scene);m[SIG]=mesh_sig(r);m[GRA]=graph(m);m[P+'原支承探针']=n;m[P+'依据']=SRC
 def node(kind,label):
  n=t.nodes.new(kind);n.name=P+label;n.label=P+label;return n
 def bind(a,socket):
  if isinstance(a,(int,float,tuple)):socket.default_value=a
  else:t.links.new(a,socket)
 g=node('ShaderNodeNewGeometry','原世界位置')
 sub=node('ShaderNodeVectorMath','相对旧西北角');sub.operation='SUBTRACT';bind(g.outputs['Position'],sub.inputs[0]);bind(tuple(A),sub.inputs[1])
 def dot(ax,label):
  q=node('ShaderNodeVectorMath',label);q.operation='DOT_PRODUCT';bind(sub.outputs['Vector'],q.inputs[0]);bind(tuple(ax),q.inputs[1]);return q.outputs['Value']
 ss=dot(T,'沿路轴');dd=dot(N,'道路法向')
 def mathop(op,a,b,label):
  q=node('ShaderNodeMath',label);q.operation=op;bind(a,q.inputs[0]);bind(b,q.inputs[1]);return q.outputs[0]
 sx=mathop('MULTIPLY',mathop('GREATER_THAN',ss,S0,'西界'),mathop('LESS_THAN',ss,S1,'东界'),'轴向窗')
 dy=mathop('MULTIPLY',mathop('GREATER_THAN',dd,D0,'南界'),mathop('LESS_THAN',dd,D1,'北界'),'法向窗')
 mask=mathop('MULTIPLY',sx,dy,'局部有效区')
 mix=node('ShaderNodeMixShader','追加局部混合');t.links.new(mask,mix.inputs[0]);t.links.new(old.outputs[0],mix.inputs[1]);t.links.new(stone,mix.inputs[2]);t.links.new(mix.outputs[0],out.inputs['Surface'])
 bpy.context.view_layer.update();return check(scene)
def evaluator(socket,p):
 """Follow the actual saved Geometry/Vector Math/Math mask sockets, independent of constant values above."""
 def inp(i):return evaluator(i.links[0].from_socket,p) if i.is_linked else val(i.default_value)
 n=socket.node
 if n.type=='NEW_GEOMETRY':
  assert socket.name=='Position';return tuple(p)
 if n.type=='SEPXYZ':return inp(n.inputs[0])['XYZ'.index(socket.name)]
 if n.type=='VECT_MATH':
  a,b=Vector(inp(n.inputs[0])),Vector(inp(n.inputs[1]))
  if n.operation=='SUBTRACT':return tuple(a-b)
  if n.operation=='DOT_PRODUCT':return a.dot(b)
 if n.type=='MATH':
  a,b=inp(n.inputs[0]),inp(n.inputs[1])
  if n.operation=='MULTIPLY':return a*b
  if n.operation=='GREATER_THAN':return float(a>b)
  if n.operation=='LESS_THAN':return float(a<b)
 raise AssertionError((n.name,n.type,getattr(n,'operation',None),socket.name))
def check(scene):
 r=scene.objects[ROAD];m,old,out,stone=sockets(scene);t=m.node_tree;mix=t.nodes[MIX]
 assert out.inputs['Surface'].links[0].from_node==mix and mix.inputs[1].links[0].from_node==old and mix.inputs[2].links[0].from_socket==stone
 old_link=(old.name,old.outputs[0].identifier,out.name,out.inputs['Surface'].identifier)
 assert graph(m,old_link)==m[GRA] and mesh_sig(r)==m[SIG]
 assert len([q for q in t.nodes if q.name.startswith(P)])==12
 assert all(q.is_linked for q in mix.inputs)
 n=raycheck(scene);assert n==m[P+'原支承探针']
 mask=mix.inputs[0].links[0].from_socket;old_mask=old.inputs[0].links[0].from_socket
 for p in samples(scene):
  assert evaluator(mask,p)==1 and evaluator(old_mask,p)==0
 outside=0
 for s,d in ((S0-.05,10),(S1+.05,10),(10,D0-.01),(10,D1+.01),(0,0),(28,11),(-3,10),(42,11)):
  p=w(s,d,0);assert evaluator(mask,p)==0;outside+=1
 # Old 114 route actual native mask remains active where previously confirmed,
 # and all old input links and node values are protected by the graph hash.
 for x,y,h in ((2,156,1),(12,158,1),(32,160,1),(33.01,160,0),(2,162.01,0),(-5,158,0)):
  p=Vector((x,y,0));assert evaluator(mask,p)==0 and evaluator(old_mask,p)==h;outside+=1
 return {'native_road_vertices':len(r.data.vertices),'native_road_faces':len(r.data.polygons),'geometry_unchanged':True,'new_geometry':0,'nominal_length_m':S1-S0,'nominal_area_m2':round((S1-S0)*(sections(scene)((S0+S1)/2)[1]-sections(scene)((S0+S1)/2)[0]),2),'actual_road_support_rays':n,'new_shader_mask_positive_samples':n,'old_mask_and_outside_controls':outside,'entire_old_material_graph_preserved':True}
