"""Observed intermittent west infield-side dark slots, surface representation only."""
import bpy,math,hashlib,json
from mathutils import Vector
from refine_west_track import axes
WEST='西场 · 西侧窄红色面层';EAST='西场 · 东侧窄红色面层'
MAT='西场西窄红带 · 实见间断狭槽表面'
P='西槽074 · '
OLD='西场窄侧带 · 原橙红跑道色'
SOURCE='校方全景69066372/f、69066373/r、69066374/l，同一西看台边不同机位可辨连续间歇深色细槽；只作表面视觉复原，不确认真实排水功能、槽深、地下管道、尺寸或完整周长。尺寸按图像和原场轴估配。'
Y0,Y1=-40.32,40.32
STEP,LENGTH,WIDTH=.56,.26,.038
D=.25
N=144
def val(q):
 if q is None or isinstance(q,(str,bool,int,float)):return q
 if hasattr(q,'name'):return q.name
 try:return tuple(val(x)for x in q)
 except TypeError:return type(q).__name__
def graph(m,restore=None):
 ns=[];t=m.node_tree
 for n in sorted(t.nodes,key=lambda v:v.name):
  if n.name.startswith(P):continue
  attrs=[(k,val(getattr(n,k)))for k in ('operation','data_type','blend_type','noise_dimensions','voronoi_dimensions','feature','distance','offset','offset_frequency','squash','squash_frequency','is_active_output','normalize','distribution','subsurface_method','invert') if hasattr(n,k)]
  ins=[(i.identifier,val(i.default_value)) for i in n.inputs if hasattr(i,'default_value')]
  ramp=None
  if hasattr(n,'color_ramp'):
   r=n.color_ramp;ramp=(r.interpolation,r.color_mode,r.hue_interpolation,[(float(e.position),tuple(e.color))for e in r.elements])
  ns.append((n.name,n.bl_idname,attrs,ins,ramp))
 ll=[(l.from_node.name,l.from_socket.identifier,l.to_node.name,l.to_socket.identifier)for l in t.links if not(l.from_node.name.startswith(P)or l.to_node.name.startswith(P))]
 if restore:ll.append(restore)
 return hashlib.sha256(json.dumps([ns,sorted(ll)],ensure_ascii=False,sort_keys=True).encode()).hexdigest()
def sig(o):
 h=hashlib.sha256(repr((o.name,tuple(tuple(r)for r in o.matrix_world),o.hide_render,o.hide_viewport)).encode())
 for v in o.data.vertices:h.update(repr(tuple(v.co)).encode())
 for f in o.data.polygons:h.update(repr((tuple(f.vertices),f.material_index)).encode())
 return h.hexdigest()
def evaluator(socket,pos):
 def inp(i):return evaluator(i.links[0].from_socket,pos) if i.is_linked else val(i.default_value)
 n=socket.node
 if n.type=='NEW_GEOMETRY':assert socket.name=='Position';return tuple(pos)
 if n.type=='VECT_MATH':
  a,b=Vector(inp(n.inputs[0])),Vector(inp(n.inputs[1]))
  if n.operation=='SUBTRACT':return tuple(a-b)
  if n.operation=='DOT_PRODUCT':return a.dot(b)
 if n.type=='MATH':
  a,b=inp(n.inputs[0]),inp(n.inputs[1])
  if n.operation=='SUBTRACT':return a-b
  if n.operation=='DIVIDE':return a/b
  if n.operation=='FRACT':return a-math.floor(a)
  if n.operation=='ABSOLUTE':return abs(a)
  if n.operation=='GREATER_THAN':return float(a>b)
  if n.operation=='LESS_THAN':return float(a<b)
  if n.operation=='MULTIPLY':return a*b
 raise ValueError((n.name,n.type))
def points(data):
 c,u,v,w,_=axes(data);xc=-w/2-D
 def p(x,y):return c+u*x+v*y+Vector((0,0,.0575))
 for i in range(N):
  y=Y0+(i+.5)*STEP
  yield p(xc,y),1
  yield p(xc,y+STEP*.37),0
  yield p(xc+WIDTH,y),0
 for y in (Y0-.2,Y1+.2):yield p(xc,y),0
 for x in (xc-.18,xc+.18):
  for y in (-38.,-12.,0.,23.,38.):yield p(x,y),0
def apply(scene,data):
 a,b=scene.objects[WEST],scene.objects[EAST];old=a.data.materials[0]
 assert old.name==OLD and b.data.materials[0]==old and a.data.users==1 and b.data.users==1
 assert MAT not in bpy.data.materials and old.use_nodes and not any(n.name.startswith(P)for n in old.node_tree.nodes)
 c,u,v,w,_=axes(data);xc=-w/2-D
 m=old.copy();m.name=MAT;n=m.node_tree.nodes;l=m.node_tree.links
 m['原西带网格签名']=sig(a);m['原东带网格签名']=sig(b);m['原共享材质图签名']=graph(old);m['原材质名']=old.name;m['依据']=SOURCE
 def node(typ,label):
  q=n.new(typ);q.name=P+label;q.label=P+label;return q
 def put(a,s):
  if isinstance(a,(float,int,tuple)):s.default_value=a
  else:l.new(a,s)
 def op(typ,a,b,lab):
  q=node('ShaderNodeMath',lab);q.operation=typ;put(a,q.inputs[0]);put(b,q.inputs[1]);return q.outputs[0]
 def vec(typ,a,b,lab,out):
  q=node('ShaderNodeVectorMath',lab);q.operation=typ;put(a,q.inputs[0]);put(b,q.inputs[1]);return q.outputs[out]
 geom=node('ShaderNodeNewGeometry','原世界位置')
 q=vec('SUBTRACT',geom.outputs['Position'],tuple(c),'相对原场心','Vector')
 x=vec('DOT_PRODUCT',q,tuple(u),'横向投影','Value')
 y=vec('DOT_PRODUCT',q,tuple(v),'纵向投影','Value')
 dx=op('ABSOLUTE',op('SUBTRACT',x,xc,'横向偏差'),0.,'横向距离')
 mx=op('LESS_THAN',dx,WIDTH/2,'狭槽宽度')
 phase=op('FRACT',op('DIVIDE',op('SUBTRACT',y,Y0,'沿西带起点'),STEP,'间距'),0.,'周期相位')
 ly=.5-LENGTH/STEP/2;hy=.5+LENGTH/STEP/2
 slot=op('MULTIPLY',op('GREATER_THAN',phase,ly,'槽前端'),op('LESS_THAN',phase,hy,'槽后端'),'间断长度')
 yr=op('MULTIPLY',op('GREATER_THAN',y,Y0,'已证南界'),op('LESS_THAN',y,Y1,'已证北界'),'已证直段')
 mask=op('MULTIPLY',op('MULTIPLY',mx,slot,'狭长暗口'),yr,'总表面掩模')
 p=node('ShaderNodeBsdfPrincipled','狭槽暗色');p.inputs['Base Color'].default_value=(.025,.016,.012,1);p.inputs['Roughness'].default_value=.96
 bump=node('ShaderNodeBump','仅微表面凹感');bump.invert=True;bump.inputs['Strength'].default_value=.24;bump.inputs['Distance'].default_value=.004;l.new(mask,bump.inputs['Height']);l.new(bump.outputs['Normal'],p.inputs['Normal'])
 out,=[z for z in n if z.type=='OUTPUT_MATERIAL' and z.is_active_output];orig=out.inputs['Surface'].links[0].from_socket
 mix=node('ShaderNodeMixShader','原红带与暗槽');l.new(mask,mix.inputs[0]);l.new(orig,mix.inputs[1]);l.new(p.outputs[0],mix.inputs[2]);l.new(mix.outputs[0],out.inputs['Surface'])
 a.data.materials[0]=m
 bpy.context.view_layer.update();return check(scene,data)
def check(scene,data):
 a,b=scene.objects[WEST],scene.objects[EAST];m=a.data.materials[0];old=b.data.materials[0]
 assert m.name==MAT and m.users==1 and old.name==OLD and a.visible_get() and b.visible_get()
 assert m['原西带网格签名']==sig(a) and m['原东带网格签名']==sig(b)
 n=m.node_tree.nodes;mix=n[P+'原红带与暗槽'];orig=mix.inputs[1].links[0].from_socket
 out,=[z for z in n if z.type=='OUTPUT_MATERIAL' and z.is_active_output]
 assert out.inputs['Surface'].links[0].from_node==mix and mix.inputs[2].links[0].from_node==n[P+'狭槽暗色']
 assert graph(old)==m['原共享材质图签名']==graph(m,(orig.node.name,orig.identifier,out.name,out.inputs['Surface'].identifier))
 dg=bpy.context.evaluated_depsgraph_get();mask=mix.inputs[0].links[0].from_socket;ones=zeros=0
 for p,want in points(data):
  assert evaluator(mask,p)==want,(tuple(p),want,evaluator(mask,p))
  q=p.copy();q.z=.25
  ok,hit,_,_,ob,_=scene.ray_cast(dg,q,Vector((0,0,-1)),distance=.25)
  assert ok and ob==a and abs(hit.z-.0575)<.0001,(tuple(p),ob and ob.name,hit)
  if want:ones+=1
  else:zeros+=1
 assert ones==N
 return {'unchanged_physical_meshes':2,'applied_material_only':1,'surface_visual_slots':ones,'actual_mask_non_slot_controls':zeros,'unchanged_surface_rays':ones+zeros,'nominal_visible_straight_refinement_m':round(Y1-Y0,2)}
