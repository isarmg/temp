"""B105 east entrance / B020 west courtyard: real stone surface and conservative missing edge."""
import bpy,bmesh,hashlib,json,struct
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_scope_correction import inside
from refine_dorm9_se_lower2025 import satellite_overlay
COL='教14东院 · 阶梯教室西侧连续灰石'
NAME='教14东院 · 原路至阶梯教室西墙灰石续面'
P='教14东院001 · ';MAT=P+'原路限域石板';STONE=P+'新续面灰石'
ROOT='B105 · 地调楼（教14楼） · w1213749876'
LECTURE='B020 · 阶梯教室 · w299166888'
R='residential · w437731463';GROUND='OSM 校园地表'
STAIR='B105 · 东入口 · 石阶';RAMP='B105 · 东入口 · 石材坡道'
BASE='阶梯教室西面 · 浅灰勒脚';DOOR='阶梯教室西南 · 小门凹框'
Y0,Y1,X1=237.3,254.8,210.82;Z=.0517;BOT=-.028
SRC='校方2023全景001/b、f、l、r及独立002/f、003/l：教14东主门与老阶梯教室西墙之间连续灰石板；在原路网和旧门之间仅补保守裸地、修已证原路材质。'
def sig(o,include_material=True):
 h=hashlib.sha256()
 for v in o.data.vertices:h.update(struct.pack('<3f',*v.co))
 for f in o.data.polygons:h.update(struct.pack('<II',len(f.vertices),f.material_index));h.update(struct.pack('<'+'I'*len(f.vertices),*f.vertices))
 return [o.parent.name if o.parent else '',[round(x,6)for r in o.matrix_world for x in r],h.hexdigest(),[m.name for m in o.data.materials]if include_material else [],o.hide_viewport,o.hide_render]
def val(q):
 if q is None or isinstance(q,(str,bool,int,float)):return q
 if hasattr(q,'name'):return q.name
 try:return tuple(val(x)for x in q)
 except TypeError:return type(q).__name__
def graph(m,restore=None):
 t=m.node_tree;ns=[]
 for n in sorted(t.nodes,key=lambda v:v.name):
  if n.name.startswith(P):continue
  attrs=[(k,val(getattr(n,k)))for k in ('operation','data_type','blend_type','noise_dimensions','voronoi_dimensions','feature','distance','offset','offset_frequency','squash','squash_frequency','is_active_output','normalize','distribution','subsurface_method','invert')if hasattr(n,k)]
  ins=[(i.identifier,val(i.default_value))for i in n.inputs if hasattr(i,'default_value')]
  ramp=None
  if hasattr(n,'color_ramp'):
   r=n.color_ramp;ramp=(r.interpolation,r.color_mode,r.hue_interpolation,[(float(e.position),tuple(e.color))for e in r.elements])
  ns.append((n.name,n.bl_idname,attrs,ins,ramp))
 links=[(l.from_node.name,l.from_socket.identifier,l.to_node.name,l.to_socket.identifier)for l in t.links if not(l.from_node.name.startswith(P)or l.to_node.name.startswith(P))]
 if restore:links.append(restore)
 return hashlib.sha256(json.dumps([ns,sorted(links)],ensure_ascii=False,sort_keys=True).encode()).hexdigest()
def world(o):return [o.matrix_world@v.co for v in o.data.vertices]
def context(s):
 root,lecture,r,st,rp,base,door=[s.objects[n]for n in(ROOT,LECTURE,R,STAIR,RAMP,BASE,DOOR)]
 assert root.get('档案编号')=='B105' and root.get('地图ID')=='w1213749876' and lecture.get('档案编号')=='B020' and lecture.get('地图ID')=='w299166888'
 assert st.parent==root and rp.parent==root and base.parent==lecture and door.parent==lecture and len(st.data.vertices)==40 and len(rp.data.vertices)==8
 assert min(v.x for v in world(base))>211.06 and min(v.x for v in world(door))>211.21
 v=world(r);assert len(v)==71 and max(q.z for q in v)-min(q.z for q in v)<.00001 and abs(v[0].z-Z)<.0001
 def edges(y):
  xs=[a.x+(b.x-a.x)*(y-a.y)/(b.y-a.y)for e in r.data.edges for a,b in ((v[e.vertices[0]],v[e.vertices[1]]),)if min(a.y,b.y)<=y<max(a.y,b.y)]
  assert xs and 4.99<max(xs)-min(xs)<5.1,(y,xs)
  return min(xs),max(xs)
 return edges
def probe_strip(edges):
 for j in range(140):
  y=Y0+(Y1-Y0)*(j+.5)/140;a=edges(y)[1]+.006
  for k in range(10):yield a+(X1-a)*(k+.5)/10,y
def probe_road(edges):
 for j in range(70):
  y=Y0+(Y1-Y0)*(j+.5)/70;a,b=edges(y)
  for k in range(10):yield a+(b-a)*(k+.5)/10,y
def cast(s,d,x,y):
 h,p,_,_,o,_=s.ray_cast(d,Vector((x,y,.24)),Vector((0,0,-1)),distance=.4)
 return (o.name,p.z)if h else None
def bv(o,d=None):
 o=o.evaluated_get(d)if d else o
 return BVHTree.FromPolygons(world(o),[tuple(f.vertices)for f in o.data.polygons],all_triangles=False)if o.data.polygons else None
def no_collision(s,d,new):
 t=bv(new);count=0
 def near(ps):return not(min(q.x for q in ps)>X1 or max(q.x for q in ps)<208.2 or min(q.y for q in ps)>Y1 or max(q.y for q in ps)<Y0 or min(q.z for q in ps)>Z or max(q.z for q in ps)<BOT)
 for old in s.objects:
  if old.type!='MESH' or old==new or old.name==GROUND or old.hide_viewport or old.hide_render or old.hide_get():continue
  if old.name=='S2B_50TMK_20260923_0_L2A':assert satellite_overlay(old);continue
  if not near([old.matrix_world@Vector(q)for q in old.bound_box]):continue
  q=bv(old,d)
  if q:assert not t.overlap(q),(NAME,old.name);count+=1
 for i in d.object_instances:
  if not i.is_instance or i.object.type!='MESH':continue
  o=i.object
  if not near([i.matrix_world@Vector(q)for q in o.bound_box])or not o.data.polygons:continue
  q=BVHTree.FromPolygons([i.matrix_world@v.co for v in o.data.vertices],[tuple(f.vertices)for f in o.data.polygons],all_triangles=False)
  assert not t.overlap(q),(NAME,o.name,'instance');count+=1
 return count
def node(t,kind,name):
 n=t.nodes.new(kind);n.name=P+name;n.label=P+name;return n
def stone(t):
 l=t.links;g=node(t,'ShaderNodeNewGeometry','世界坐标');b=node(t,'ShaderNodeTexBrick','长灰石缝');b.offset=.5;b.offset_frequency=2
 for k,v in {'Scale':1.,'Brick Width':.78,'Row Height':1.15,'Mortar Size':.004,'Mortar Smooth':.0012,'Color1':(.39,.383,.355,1),'Color2':(.54,.526,.49,1),'Mortar':(.255,.25,.235,1)}.items():b.inputs[k].default_value=v
 l.new(g.outputs['Position'],b.inputs['Vector']);p=node(t,'ShaderNodeBsdfPrincipled','灰石表面');p.inputs['Roughness'].default_value=.87;l.new(b.outputs['Color'],p.inputs['Base Color'])
 bump=node(t,'ShaderNodeBump','石缝微表面');bump.invert=True;bump.inputs['Strength'].default_value=.17;bump.inputs['Distance'].default_value=.004;l.new(b.outputs['Fac'],bump.inputs['Height']);l.new(bump.outputs['Normal'],p.inputs['Normal'])
 return g,p
def material(r):
 old=r.data.materials[0];assert old.name=='旧干沥青' and r.data.users==1 and old.use_nodes
 m=old.copy();m.name=MAT;t=m.node_tree;l=t.links
 out,=[q for q in t.nodes if q.type=='OUTPUT_MATERIAL'and q.is_active_output]
 orig=out.inputs['Surface'].links[0].from_socket;g,p=stone(t)
 sep=node(t,'ShaderNodeSeparateXYZ','世界Y');l.new(g.outputs['Position'],sep.inputs[0])
 a=node(t,'ShaderNodeMath','南界');a.operation='GREATER_THAN';a.inputs[1].default_value=Y0;l.new(sep.outputs['Y'],a.inputs[0])
 b=node(t,'ShaderNodeMath','北界');b.operation='LESS_THAN';b.inputs[1].default_value=Y1;l.new(sep.outputs['Y'],b.inputs[0])
 mask=node(t,'ShaderNodeMath','限域');mask.operation='MULTIPLY';l.new(a.outputs[0],mask.inputs[0]);l.new(b.outputs[0],mask.inputs[1])
 mix=node(t,'ShaderNodeMixShader','原沥青保留外层');l.new(mask.outputs[0],mix.inputs[0]);l.new(orig,mix.inputs[1]);l.new(p.outputs[0],mix.inputs[2]);l.new(mix.outputs[0],out.inputs['Surface'])
 r.data.materials[0]=m;return old
def island():
 m=bpy.data.materials.new(STONE);m.use_nodes=True;m.diffuse_color=(.47,.46,.43,1);t=m.node_tree;_,p=stone(t);out=next(q for q in t.nodes if q.type=='OUTPUT_MATERIAL');t.links.new(p.outputs[0],out.inputs['Surface']);return m
def maskvalue(sock,p):
 def inp(i):return maskvalue(i.links[0].from_socket,p)if i.is_linked else val(i.default_value)
 n=sock.node
 if n.type=='NEW_GEOMETRY':assert sock.name=='Position';return tuple(p)
 if n.type=='SEPXYZ':return inp(n.inputs[0])['XYZ'.index(sock.name)]
 if n.type=='MATH':
  a,b=map(inp,n.inputs[:2])
  if n.operation=='GREATER_THAN':return float(a>b)
  if n.operation=='LESS_THAN':return float(a<b)
  if n.operation=='MULTIPLY':return a*b
 raise AssertionError((n.name,sock.name))
def exact_mask(t,mix):
 mask=mix.inputs[0].links[0].from_socket
 assert mask.node==t.nodes[P+'限域'] and mask.node.operation=='MULTIPLY'
 sep=t.nodes[P+'世界Y'];g=t.nodes[P+'世界坐标']
 assert sep.inputs[0].links[0].from_node==g and sep.inputs[0].links[0].from_socket.name=='Position'
 for k,label,op,y in ((0,'南界','GREATER_THAN',Y0),(1,'北界','LESS_THAN',Y1)):
  n=t.nodes[P+label]
  assert mask.node.inputs[k].links[0].from_node==n and n.operation==op
  assert not n.inputs[1].is_linked and abs(n.inputs[1].default_value-y)<.00001
  assert n.inputs[0].links[0].from_node==sep and n.inputs[0].links[0].from_socket.name=='Y'
 return mask

def apply(s):
 assert COL not in bpy.data.collections;edges=context(s);d=bpy.context.evaluated_depsgraph_get();r=s.objects[R];q=list(probe_strip(edges));zr=world(r)[0].z
 for x,y in q:
  h=cast(s,d,x,y);assert h and h[0]==GROUND and abs(h[1]+.02)<.00015,(x,y,h)
 road=bv(r,d)
 for x,y in probe_road(edges):
  pt=road.ray_cast(Vector((x,y,.4)),Vector((0,0,-1)),.5)[0];assert pt and abs(pt.z-zr)<.0001
 names={ROOT,LECTURE,GROUND,'自然分枝树干','分段绿篱（非逐株定位）'}
 names|={o.name for o in s.objects if o.type=='MESH'and o.parent in (s.objects[ROOT],s.objects[LECTURE])}
 c=bpy.data.collections.new(COL);s.collection.children.link(c);c['实景']=SRC;c['旧签名']=json.dumps({n:sig(s.objects[n])for n in names},ensure_ascii=False);c['旧裸底']=len(q);c['旧路网格']=json.dumps(sig(r,False));old=material(r);c['旧材质']=old.name;c['旧材质图']=graph(old)
 v=[];f=[];N=175
 for i in range(N+1):
  y=Y0+(Y1-Y0)*i/N;a=edges(y)[1]+.006;assert X1-a>1.8
  assert all(inside(Vector((x,y,zr)))for x in(a,X1))
  v.extend([(a,y,BOT),(X1,y,BOT),(X1,y,zr),(a,y,zr)])
  if i:
   j=4*(i-1);f.extend([(j,j+4,j+5,j+1),(j+1,j+5,j+6,j+2),(j+2,j+6,j+7,j+3),(j+3,j+7,j+4,j)])
 f.extend([(0,1,2,3),(4*N+3,4*N+2,4*N+1,4*N)])
 me=bpy.data.meshes.new(NAME);me.from_pydata(v,[],f);me.update();assert not me.validate()
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free()
 ob=bpy.data.objects.new(NAME,me);c.objects.link(ob);ob.data.materials.append(island());ob['实景']=SRC
 bpy.context.view_layer.update();return check(s)
def check(s):
 c=bpy.data.collections[COL];assert len(c.objects)==1 and c['实景']==SRC;new=c.objects[NAME];r=s.objects[R];d=bpy.context.evaluated_depsgraph_get();edges=context(s)
 for n,v in json.loads(c['旧签名']).items():assert sig(s.objects[n])==v,n
 assert sig(r,False)==json.loads(c['旧路网格'])
 m=r.data.materials[0];assert m.name==MAT and m.users==1;old=bpy.data.materials[c['旧材质']];t=m.node_tree;mix=t.nodes[P+'原沥青保留外层'];out,=[q for q in t.nodes if q.type=='OUTPUT_MATERIAL'and q.is_active_output]
 orig=mix.inputs[1].links[0].from_socket;assert mix.inputs[2].links[0].from_node.name==P+'灰石表面'and out.inputs['Surface'].links[0].from_node==mix
 assert graph(old)==c['旧材质图']==graph(m,(orig.node.name,orig.identifier,out.name,out.inputs['Surface'].identifier))
 mask=exact_mask(t,mix)
 for ma in (m,new.data.materials[0]):
  br=ma.node_tree.nodes[P+'长灰石缝'];assert abs(br.inputs['Brick Width'].default_value-.78)<.00001 and abs(br.inputs['Row Height'].default_value-1.15)<.00001 and br.inputs['Vector'].links[0].from_node.name==P+'世界坐标'
 bm=bmesh.new();bm.from_mesh(new.data);assert all(e.is_manifold for e in bm.edges)and bm.calc_volume(signed=True)>0;bm.free()
 count=no_collision(s,d,new);q=list(probe_strip(edges));assert len(q)==c['旧裸底'];zr=world(r)[0].z
 for x,y in q:
  h=cast(s,d,x,y);assert h and h[0]==NAME and abs(h[1]-zr)<.00015,(x,y,h)
 road=bv(r,d);surfaces=0
 for x,y in probe_road(edges):
  pt=road.ray_cast(Vector((x,y,.4)),Vector((0,0,-1)),.5)[0];assert pt and abs(pt.z-zr)<.0001 and maskvalue(mask,(x,y,zr))==1
  surfaces+=1
 for y in(Y0-.04,Y1+.04,Y0-4,Y1+4,180.,225.,262.):
  a,b=edges(y)
  for x in(a+.05,(a+b)/2,b-.05):assert maskvalue(mask,(x,y,zr))==0
 seam=0
 for j in range(40):
  y=Y0+(Y1-Y0)*(j+.5)/40;a,b=edges(y)
  for x,n in((b-.035,R),(b+.045,NAME),(X1-.035,NAME),(X1+.035,GROUND)):
   h=cast(s,d,x,y);assert h and h[0]==n,(x,y,h);seam+=1
 area=sum((Y1-Y0)/140*(X1-(edges(Y0+(Y1-Y0)*(j+.5)/140)[1]+.006))for j in range(140))
 roadarea=sum((Y1-Y0)/140*(edges(Y0+(Y1-Y0)*(j+.5)/140)[1]-edges(Y0+(Y1-Y0)*(j+.5)/140)[0])for j in range(140))
 result={'area_m2':area,'material_area_m2':roadarea,'old_ground':len(q),'new_surface':len(q),'road_real_mesh_mask':surfaces,'outside_mask_controls':21,'seam_rays':seam,'old_signatures':len(json.loads(c['旧签名'])),'nearby_bvh_or_instance':count}
 print(result,flush=True);return result
