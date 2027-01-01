"""B105 north rooftop three persistent visible tone fields. No fabricated elevation or hardware."""
import bpy,hashlib,json
from mathutils import Vector
from refine_teach14_roof_projections import BASE,NW,U,V,Z,pt,check as old_roof
TAG='教14北屋面 · '
MAT=TAG+'三期实见色区'
MARK='B105北屋面原材质图签名'
# Exact conservative intersections of all three registered roof views.
FIELDS=(
 ('西段',3.10,10.25,7.72,14.11,(.75,.76,.74)),
 ('东北段',11.34,18.35,7.80,14.62,(1.05,1.05,1.035)),
 ('东南段',11.34,18.15,16.15,22.30,(1.17,1.16,1.14)),
)
SRC='Wayback12718、49999、41468 三期相对屋边登记的北侧三个色区；不恢复未知太阳能/设备分条，不改变实际屋面高度。'
def signature(o):
 return hashlib.sha256(repr(([tuple(v.co) for v in o.data.vertices],[(tuple(p.vertices),p.material_index) for p in o.data.polygons],tuple(m.name for m in o.data.materials),tuple(tuple(r) for r in o.matrix_world))).encode()).hexdigest()
def graph(m):
 t=m.node_tree
 def val(a):
  try:return tuple(a)
  except TypeError:return a
 nodes=[]
 for n in t.nodes:
  x=[n.name,n.bl_idname,[(s.name,val(s.default_value)) for s in n.inputs if hasattr(s,'default_value')]]
  if n.type=='VALTORGB':x.append([(e.position,tuple(e.color)) for e in n.color_ramp.elements])
  nodes.append(x)
 return hashlib.sha256(repr((nodes,[(l.from_node.name,l.from_socket.name,l.to_node.name,l.to_socket.name) for l in t.links])).encode()).hexdigest()
def shader(m):
 t=m.node_tree;n=t.nodes;l=t.links
 p=n['Principled BSDF'];base=p.inputs['Base Color'];assert base.is_linked
 prior=base.links[0].from_socket
 geo=n.new('ShaderNodeNewGeometry');geo.name=TAG+'真实世界坐标'
 sub=n.new('ShaderNodeVectorMath');sub.name=TAG+'原屋顶西北原点';sub.operation='SUBTRACT';sub.inputs[1].default_value=Vector((NW.x,NW.y,0));l.new(geo.outputs['Position'],sub.inputs[0])
 dot=U.dot(V);d=1.-dot*dot
 dual=((U-V*dot)/d,(V-U*dot)/d)
 def axis(k,v):
  a=n.new('ShaderNodeVectorMath');a.name=TAG+k;a.operation='DOT_PRODUCT';a.inputs[1].default_value=Vector((v.x,v.y,0));l.new(sub.outputs['Vector'],a.inputs[0]);return a.outputs['Value']
 u,v=axis('真实u',dual[0]),axis('真实v',dual[1])
 def mathnode(name,op,a,b):
  m=n.new('ShaderNodeMath');m.name=TAG+name;m.operation=op
  for i,s in enumerate((a,b)):
   if isinstance(s,(float,int)):m.inputs[i].default_value=s
   else:l.new(s,m.inputs[i])
  return m.outputs[0]
 for name,a,b,c,d,rgb in FIELDS:
  lu=mathnode(name+'u起','GREATER_THAN',u,a);hu=mathnode(name+'u止','LESS_THAN',u,b)
  lv=mathnode(name+'v起','GREATER_THAN',v,c);hv=mathnode(name+'v止','LESS_THAN',v,d)
  x=mathnode(name+'u内','MULTIPLY',lu,hu);y=mathnode(name+'v内','MULTIPLY',lv,hv)
  w=mathnode(name+'范围','MULTIPLY',x,y)
  mix=n.new('ShaderNodeMixRGB');mix.name=TAG+name+'色区';mix.blend_type='MULTIPLY';mix.use_clamp=False
  l.new(w,mix.inputs[0]);l.new(prior,mix.inputs[1]);mix.inputs[2].default_value=(*rgb,1);prior=mix.outputs[0]
 l.new(prior,base)
def apply(scene):
 o=scene.objects[BASE];assert not o.get(MARK)
 s=o.material_slots[0];old=s.material;assert s.link=='DATA' and old.name=='教学楼 · 暖灰屋面'
 o[MARK]=graph(old);o[TAG+'原网格']=signature(o);o[TAG+'来源']=SRC
 m=old.copy();m.name=MAT;shader(m);s.link='OBJECT';s.material=m
 o[TAG+'新材质图']=graph(m)
 bpy.context.view_layer.update();return check(scene)
def evalmask(m,k,p):
 # Interpret the actual serialized mask node graph, not a duplicate of the
 # documented formulas. This tests all current link and threshold values.
 q=m.node_tree.nodes[TAG+k+'范围'].outputs[0]
 def inp(s):
  return read(s.links[0].from_socket) if s.is_linked else s.default_value
 def read(s):
  n=s.node
  if n.type=='NEW_GEOMETRY':
   assert s.name=='Position';return p
  if n.type=='VECT_MATH':
   a=Vector(inp(n.inputs[0]));b=Vector(inp(n.inputs[1]))
   if n.operation=='SUBTRACT':return a-b
   assert n.operation=='DOT_PRODUCT';return a.dot(b)
  assert n.type=='MATH'
  a=inp(n.inputs[0]);b=inp(n.inputs[1])
  if n.operation=='GREATER_THAN':return float(a>b)
  if n.operation=='LESS_THAN':return float(a<b)
  assert n.operation=='MULTIPLY';return a*b
 return read(q)
def check(scene):
 o=scene.objects[BASE];slot=o.material_slots[0];m=slot.material;old=o.data.materials[0]
 assert slot.link=='OBJECT' and m.name==MAT and old.name=='教学楼 · 暖灰屋面' and graph(old)==o[MARK] and signature(o)==o[TAG+'原网格'] and graph(m)==o[TAG+'新材质图']
 assert all(all(x.material!=m for x in other.material_slots) for other in scene.objects if other.type=='MESH' and other!=o)
 q=m.node_tree.nodes;last=q['Principled BSDF'].inputs['Base Color'].links[0].from_node;assert last.name==TAG+FIELDS[-1][0]+'色区'
 n=0;hits=0;dg=bpy.context.evaluated_depsgraph_get()
 for name,a,b,c,d,rgb in FIELDS:
  mix=q[TAG+name+'色区'];assert mix.blend_type=='MULTIPLY' and not mix.use_clamp and all(abs(x-y)<1e-5 for x,y in zip(mix.inputs[2].default_value,(*rgb,1)))
  for i in range(7):
   for j in range(7):
    x=a+(b-a)*(i+.5)/7;y=c+(d-c)*(j+.5)/7;p=pt(x,y,Z)
    assert all(evalmask(m,k,p)==float(k==name) for k,*_ in FIELDS);n+=3
    # Actual physical roof and existing top frame remain unchanged.
    hit,r,_,_,ob,_=scene.ray_cast(dg,p+Vector((0,0,.18)),Vector((0,0,-1)),distance=.22)
    assert hit and ob==o and abs(r.z-Z)<.004,(name,x,y,ob.name if hit else None,r.z if hit else None);hits+=1
 controls=0
 for x,y in ((2,3),(7,6),(10.60,10.0),(18.8,12),(8,15),(10,20),(19.0,21.8),(16.5,23.2),(10,48),(2,40)):
  p=pt(x,y,Z);assert all(evalmask(m,k,p)==0. for k,*_ in FIELDS);controls+=1
 prior=old_roof(scene)
 try:
  slot.link='DATA'
  assert slot.material==old and graph(slot.material)==o[MARK]
 finally:
  slot.link='OBJECT';slot.material=m
 bpy.context.view_layer.update()
 assert slot.material==m and graph(m)==o[TAG+'新材质图']
 # No roof mesh data or height change; object-level slot revert recovers old graph.
 return {'three_material_fields_m2':round(sum((b-a)*(d-c) for _,a,b,c,d,_ in FIELDS),3),'actual_material_graph_probes':n,'actual_original_roof_surface_rays':hits,'unchanged_outside_mask_controls':controls,'existing_west_roof_qa':prior,'no_added_geometry_or_height':True,'reversible_data_material_slot':True}
