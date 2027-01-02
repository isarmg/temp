"""Actual B066/B105 east alley paving, preserving original road topology."""
import bpy,bmesh,hashlib,json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_scope_correction import inside
from refine_grandstand_west_walk import tree,sig
ROAD='service · w1478721523'
GROUND='OSM 校园地表'
WALL='B105 · 底层 · 玄灰石墙'
STAIR='B105 · 西入口 · 石阶'
B066STAIR='B066 东 · 独立门槛与浅坡'
COL='B066 · 东巷059实景暖灰砖'
NAME='B066东巷 · 教14西侧连续硬砖铺面'
MAT='B066东巷 · 原路实景暖灰砖限域'
SURF='B066东巷 · 连续暖灰砖材'
SOURCE='校方059/6664859 b/l/r清晰实见B066东墙、教14西门间连续暖灰矩形错缝砖硬地；独立058/6664860 b/l从南侧确认宽阔硬砖面与相邻两楼。四期航片核楼线与硬地区域，遮挡不量精确边缘。沿现有模型道路共边估配，非测绘。'
Y0,Y1=210.2,253.2
TOP=.04932;BOTTOM=-.025
def topo(o):
 h=hashlib.sha256(repr((o.name,tuple(tuple(a) for a in o.matrix_world),o.hide_render,o.hide_viewport)).encode())
 for v in o.data.vertices:h.update(repr(tuple(v.co)).encode())
 for p in o.data.polygons:h.update(repr((tuple(p.vertices),p.material_index)).encode())
 return h.hexdigest()
def road_edges(s,y):
 o=s.objects[ROAD];v=[o.matrix_world@p.co for p in o.data.vertices]
 x=[a.x+(b.x-a.x)*(y-a.y)/(b.y-a.y) for e in o.data.edges for a,b in ((v[e.vertices[0]],v[e.vertices[1]]),) if min(a.y,b.y)<=y<max(a.y,b.y)]
 assert x and abs(max(x)-min(x)-3.801)<.002
 return min(x),max(x)
def wall(y):
 # GIS / old retained B105 west facade outer line and .35m nominal gap.
 return 182.721+(181.045-182.721)*(y-203.885)/(263.791-203.885)-.35
def endpoint(y):
 q=wall(y)
 # Open exact old first western stair flight remains physically clear.
 if 241.9<=y<242.55:q=q+(179.66-q)*(y-241.9)/.65
 elif 242.55<=y<=249.12:q=179.66
 elif 249.12<y<249.8:q=179.66+(q-179.66)*(y-249.12)/.68
 return q
def rows(s):
 ys=sorted({Y0,Y1,241.9,242.55,249.12,249.8}|{Y0+(Y1-Y0)*i/120 for i in range(1,120)})
 for y in ys:
  a,b=road_edges(s,y);x=endpoint(y);assert x-b>3.
  yield y,b,x
def geom(s):
 v=[];f=[]
 for y,a,b in rows(s):v.extend(((a,y,BOTTOM),(b,y,BOTTOM),(a,y,TOP),(b,y,TOP)))
 for i in range(0,len(v)-4,4):f.extend(((i+2,i+3,i+7,i+6),(i,i+4,i+5,i+1),(i,i+2,i+6,i+4),(i+1,i+5,i+7,i+3)))
 i=len(v)-4;f.extend(((0,1,3,2),(i,i+2,i+3,i+1)))
 return v,f
def samples(s):
 for i in range(172):
  y=Y0+(Y1-Y0)*(i+.5)/172;_,x=road_edges(s,y);z=endpoint(y)
  for j in range(12):yield x+(z-x)*(j+.5)/12,y
def cast(s,d,x,y,z=.25):
 ok,p,_,_,o,_=s.ray_cast(d,Vector((x,y,z)),Vector((0,0,-1)),distance=.5)
 return o if ok else None,p if ok else None
def brick(n,l):
 g=n.new('ShaderNodeNewGeometry');g.name='059统一世界坐标';b=n.new('ShaderNodeTexBrick');b.name='059暖灰错缝砖';b.offset=.5;b.offset_frequency=2
 for k,v in {'Scale':1.,'Brick Width':.32,'Row Height':.20,'Mortar Size':.004,'Mortar Smooth':.0015,'Color1':(.42,.385,.34,1),'Color2':(.52,.47,.415,1),'Mortar':(.29,.27,.245,1)}.items():b.inputs[k].default_value=v
 l.new(g.outputs['Position'],b.inputs['Vector']);p=n.new('ShaderNodeBsdfPrincipled');p.name='059暖灰砖表面';p.inputs['Roughness'].default_value=.9;l.new(b.outputs['Color'],p.inputs['Base Color'])
 bump=n.new('ShaderNodeBump');bump.name='059砖缝微表面';bump.invert=True;bump.inputs['Strength'].default_value=.16;bump.inputs['Distance'].default_value=.003;l.new(b.outputs['Fac'],bump.inputs['Height']);l.new(bump.outputs['Normal'],p.inputs['Normal']);return g,p
def val(q):
 if q is None or isinstance(q,(str,bool,int,float)):return q
 if hasattr(q,'name'):return q.name
 try:return tuple(val(x) for x in q)
 except TypeError:return type(q).__name__
def graph(mat,restore=None):
 t=mat.node_tree;nn=[]
 for n in sorted(t.nodes,key=lambda v:v.name):
  if n.name.startswith('059'):continue
  attrs=[(k,val(getattr(n,k))) for k in ('operation','data_type','blend_type','noise_dimensions','voronoi_dimensions','feature','distance','offset','offset_frequency','squash','squash_frequency','is_active_output','normalize','distribution','subsurface_method','invert') if hasattr(n,k)]
  ins=[(i.identifier,val(i.default_value)) for i in n.inputs if hasattr(i,'default_value')]
  ramp=None
  if hasattr(n,'color_ramp'):
   r=n.color_ramp;ramp=(r.interpolation,r.color_mode,r.hue_interpolation,[(float(e.position),tuple(e.color)) for e in r.elements])
  nn.append((n.name,n.bl_idname,attrs,ins,ramp))
 ll=[(l.from_node.name,l.from_socket.identifier,l.to_node.name,l.to_socket.identifier) for l in t.links if not (l.from_node.name.startswith('059') or l.to_node.name.startswith('059'))]
 if restore:ll.append(restore)
 return hashlib.sha256(json.dumps([nn,sorted(ll)],ensure_ascii=False,sort_keys=True).encode()).hexdigest()
def material(road):
 old=road.data.materials[0];assert old.name=='旧干沥青' and road.data.users==1 and old.use_nodes
 m=old.copy();m.name=MAT;n=m.node_tree.nodes;l=m.node_tree.links
 out,=[o for o in n if o.type=='OUTPUT_MATERIAL' and o.is_active_output]
 orig=out.inputs['Surface'].links[0].from_socket;g,p=brick(n,l)
 sep=n.new('ShaderNodeSeparateXYZ');sep.name='059世界Y';l.new(g.outputs['Position'],sep.inputs[0])
 a=n.new('ShaderNodeMath');a.name='059南界';a.operation='GREATER_THAN';a.inputs[1].default_value=Y0;l.new(sep.outputs['Y'],a.inputs[0])
 b=n.new('ShaderNodeMath');b.name='059北界';b.operation='LESS_THAN';b.inputs[1].default_value=Y1;l.new(sep.outputs['Y'],b.inputs[0])
 mask=n.new('ShaderNodeMath');mask.name='059限域';mask.operation='MULTIPLY';l.new(a.outputs[0],mask.inputs[0]);l.new(b.outputs[0],mask.inputs[1])
 mix=n.new('ShaderNodeMixShader');mix.name='059外层保留旧路';l.new(mask.outputs[0],mix.inputs[0]);l.new(orig,mix.inputs[1]);l.new(p.outputs[0],mix.inputs[2]);l.new(mix.outputs[0],out.inputs['Surface'])
 road.data.materials[0]=m
 return old
def island_material():
 m=bpy.data.materials.new(SURF);m.use_nodes=True;m.diffuse_color=(.47,.43,.38,1);n=m.node_tree.nodes;l=m.node_tree.links;_,p=brick(n,l);out=next(o for o in n if o.type=='OUTPUT_MATERIAL');l.new(p.outputs[0],out.inputs['Surface']);return m
def apply(s):
 assert COL not in bpy.data.collections;d=bpy.context.evaluated_depsgraph_get();g=s.objects[GROUND];r=s.objects[ROAD];n=0
 for x,y in samples(s):
  h,p=cast(s,d,x,y);assert h==g and abs(p.z+.02)<1e-4,(x,y,h and h.name,p);n+=1
 c=bpy.data.collections.new(COL);s.collection.children.link(c);c['依据']=SOURCE;c['原实际地表探针']=n;c['原道路网格签名']=topo(r)
 for k in (GROUND,WALL,STAIR,B066STAIR):c['原签名·'+k]=sig(s.objects[k])
 old=material(r);c['原材质']=old.name;c['原材质图签名']=graph(old)
 v,f=geom(s);assert all(inside(q) for q in v)
 m=bpy.data.meshes.new(NAME);m.from_pydata(v,[],f);m.update()
 bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(m);bm.free()
 ob=bpy.data.objects.new(NAME,m);c.objects.link(ob);ob.data.materials.append(island_material());ob['来源']=SOURCE
 bpy.context.view_layer.update();return check(s)
def check(s):
 c=bpy.data.collections[COL];o=c.objects[NAME];r=s.objects[ROAD];g=s.objects[GROUND];v,f=geom(s)
 assert len(c.objects)==1 and len(o.data.vertices)==len(v) and len(o.data.polygons)==len(f) and topo(r)==c['原道路网格签名']
 for a,p in zip(v,o.data.vertices):assert (o.matrix_world@p.co-Vector(a)).length<.0001 and inside(a)
 for k in (GROUND,WALL,STAIR,B066STAIR):assert c['原签名·'+k]==sig(s.objects[k]),k
 bm=bmesh.new();bm.from_mesh(o.data)
 try:assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0
 finally:bm.free()
 m=r.data.materials[0];assert m.name==MAT and m.users==1 and bpy.data.materials.get(c['原材质'])
 n=m.node_tree.nodes;assert n['059南界'].operation=='GREATER_THAN' and n['059北界'].operation=='LESS_THAN' and abs(n['059南界'].inputs[1].default_value-Y0)<.0001 and abs(n['059北界'].inputs[1].default_value-Y1)<.0001
 mix=n['059外层保留旧路'];old=bpy.data.materials[c['原材质']]
 orig=mix.inputs[1].links[0].from_socket;out,=[q for q in n if q.type=='OUTPUT_MATERIAL' and q.is_active_output]
 assert orig.node.name in old.node_tree.nodes and mix.inputs[2].links[0].from_node.name=='059暖灰砖表面' and out.inputs['Surface'].links[0].from_node==mix
 assert graph(old)==c['原材质图签名']==graph(m,(orig.node.name,orig.identifier,out.name,out.inputs['Surface'].identifier))
 mask=mix.inputs[0].links[0].from_node;assert mask==n['059限域'] and mask.operation=='MULTIPLY'
 for idx,key in enumerate(('059南界','059北界')):
  nd=mask.inputs[idx].links[0].from_node;assert nd==n[key] and nd.inputs[0].links[0].from_node==n['059世界Y'] and nd.inputs[0].links[0].from_socket.name=='Y'
 sep=n['059世界Y'];assert sep.inputs[0].links[0].from_node==n['059统一世界坐标']
 for obj in (m,o.data.materials[0]):
  nodes=obj.node_tree.nodes;b=nodes['059暖灰错缝砖'];assert b.inputs['Vector'].links[0].from_node.name=='059统一世界坐标' and abs(b.inputs['Brick Width'].default_value-.32)<1e-6
 # A later authenticated door step seats directly on the known substrate.
 # First confirm exact current shape/contact and coverage at all affected
 # grid sites; only then hide this single object to replay historical rays.
 step=s.objects.get("B105西南白门 · 四级浅石阶")
 contact=None
 if step:
  from teach14_west_service_door import verify_lane_contact
  contact=verify_lane_contact(s)
  old_hidden=step.hide_get();old_render=step.hide_render
  assert not old_hidden and not old_render
  step.hide_set(True);step.hide_render=True;bpy.context.view_layer.update()
 try:
  d=bpy.context.evaluated_depsgraph_get();count=0
  for x,y in samples(s):
   h,p=cast(s,d,x,y);assert h==o and abs(p.z-TOP)<.0001,(x,y,h and h.name,p);count+=1
  assert count==c['原实际地表探针']
  for y in [Y0+(Y1-Y0)*(i+.5)/38 for i in range(38)]:
   a,b=road_edges(s,y)
   h,p=cast(s,d,b-.04,y);assert h==r and abs(p.z-TOP)<.0001,(y,h and h.name,p)
   h,p=cast(s,d,b+.04,y);assert h==o and abs(p.z-TOP)<.0001,(y,h and h.name,p)
   assert cast(s,d,endpoint(y)+.05,y)[0]!=o
  for y in (Y0-.1,Y1+.1):
   a,b=road_edges(s,y);assert cast(s,d,b+.2,y)[0]!=o and cast(s,d,(a+b)/2,y)[0]==r
  new=tree(o,d);lo=[min(a[i]for a in v)for i in range(3)];hi=[max(a[i]for a in v)for i in range(3)];near=0
  for old in s.objects:
   if old in (g,r,o) or old.type!='MESH' or old.hide_render or not old.visible_get():continue
   bb=[old.matrix_world@Vector(q)for q in old.bound_box]
   if any(max(p[k]for p in bb)<lo[k] or min(p[k]for p in bb)>hi[k] for k in range(3)):continue
   assert not new.overlap(tree(old,d)),old.name;near+=1
 finally:
  if step:
   step.hide_set(old_hidden);step.hide_render=old_render;bpy.context.view_layer.update()
 # Restored current visible geometry must still show the same exact contact.
 if step:assert verify_lane_contact(s)==contact
 rr=list(rows(s));area=sum((yy-y)*((b-a)+(bb-aa))/2 for (y,a,b),(yy,aa,bb) in zip(rr,rr[1:]))
 return {'new_closed_meshes':1,'nominal_south_north_length_m':round(Y1-Y0,3),'nominal_added_east_paving_m2':round(area,3),'original_road_mask_m2':round((Y1-Y0)*3.8,3),'real_support_and_surface_probes':count,'old_road_seam_probes':76,'outside_controls':42,'physical_bvh_pairs':near}
