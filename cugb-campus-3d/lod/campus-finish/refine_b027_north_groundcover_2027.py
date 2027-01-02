"""B027 north confirmed groundcover, conservative interior strip only."""
import bpy,bmesh,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
GROUP='清真餐厅北侧 · 校方实证苔草地被'
NAME='B027北侧 · 连续低绿地'
TAG='B027 north groundcover 2027'
GROUND='OSM 校园地表'
R0='B027 · 穆斯林餐厅 · w361378572'
R1='B038 · 家属区29号楼 · w436061475'
SOURCE='校方2024植树节45983.jhtml明确清真食堂北侧种崂峪苔草；Wayback49999和12718原生卫片同位长绿带，树冠/季节/视差不允许判完整边界。只建立保守内区低地被，不猜北门或单株。'
# Interior-only eight point strip; clipped ends not asserted as actual edges.
POLY=((-9.50,301.95),(-8.95,301.42),(24.55,301.42),(25.10,301.97),(25.10,303.68),(24.55,304.20),(-8.95,304.20),(-9.50,303.65))
BASE=-.0206;TOP=.026
def edges(p):return zip(p,p[1:]+p[:1])
def inside(x,y):
 return all((b[0]-a[0])*(y-a[1])-(b[1]-a[1])*(x-a[0])>1e-6 for a,b in edges(POLY))
def probes():
 for j in range(140):
  x=-9.50+34.60*(j+.5)/140
  for i in range(12):
   y=301.42+2.78*(i+.5)/12
   if inside(x,y):yield x,y
def cast(s,d,x,y,z=.12):
 h,p,n,_,o,_=s.ray_cast(d,Vector((x,y,z)),Vector((0,0,-1)),distance=.22)
 return o.name if h else None,p
def mat():
 n='B027北 · 低密深绿地被';m=bpy.data.materials.get(n)
 if m:return m
 m=bpy.data.materials.new(n);m.diffuse_color=(.14,.24,.065,1);m.use_nodes=True
 nd=m.node_tree.nodes;links=m.node_tree.links;q=nd.get('Principled BSDF');q.inputs['Roughness'].default_value=.91
 coords=nd.new('ShaderNodeTexCoord');noise=nd.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=21.;noise.inputs['Detail'].default_value=3.0
 ramp=nd.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=.18;ramp.color_ramp.elements[0].color=(.055,.105,.027,1);ramp.color_ramp.elements[1].position=.84;ramp.color_ramp.elements[1].color=(.205,.32,.091,1)
 bump=nd.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.22;bump.inputs['Distance'].default_value=.009
 links.new(coords.outputs['Object'],noise.inputs['Vector']);links.new(noise.outputs['Fac'],ramp.inputs[0]);links.new(ramp.outputs[0],q.inputs['Base Color']);links.new(noise.outputs['Fac'],bump.inputs['Height']);links.new(bump.outputs[0],q.inputs['Normal'])
 return m
def nearby(s):
 a=[o for o in s.objects if o.get('档案编号')=='B027' and o.get('地图ID')=='w361378572']
 b=[o for o in s.objects if o.get('档案编号')=='B038']
 assert len(a)==len(b)==1
 # Actual root footprints remain untouched; derive conservative ground clearance
 # using only lower original root vertices. Height updates irrelevant.
 def wall(o,x,sign):
  v=[o.matrix_world@p.co for p in o.data.vertices];z=min(p.z for p in v);v=[p for p in v if abs(p.z-z)<.005]
  assert len(v)==4
  hits=[]
  for p in v:
   for q in v:
    if min(p.x,q.x)<=x<=max(p.x,q.x)and abs(p.x-q.x)>.02:
     hits.append(p.y+(q.y-p.y)*(x-p.x)/(q.x-p.x))
  return max(hits)if sign else min(hits)
 for x,y in POLY:
  assert y-wall(a[0],x,True)>.95 and wall(b[0],x,False)-y>.90,(x,y)
 return a[0],b[0]
def apply(s):
 assert not s.collection.children.get(GROUP);nearby(s);d=bpy.context.evaluated_depsgraph_get();n=0
 for x,y in probes():
  name,p=cast(s,d,x,y);assert name==GROUND and abs(p.z+.02)<.0001,(x,y,name,p);n+=1
 c=bpy.data.collections.new(GROUP);s.collection.children.link(c);c['依据']=SOURCE;c['原物理支持']=n
 c['范围']='只在B027原北边与B038原南边之间内部保守低地被；两端通行、作业车路、树、北门均不改；非实测外缘。'
 vs=[(x,y,z)for z in(BASE,TOP) for x,y in POLY];l=len(POLY);fs=[tuple(range(l-1,-1,-1)),tuple(range(l,l*2))]+[(i,(i+1)%l,(i+1)%l+l,i+l)for i in range(l)]
 me=bpy.data.meshes.new(NAME);me.from_pydata(vs,[],fs);me.update();me.materials.append(mat())
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
 o=bpy.data.objects.new(NAME,me);c.objects.link(o);o[TAG]=True;o['依据']=SOURCE
 bpy.context.view_layer.update();return check(s)
def check(s):
 a,b=nearby(s);c=s.collection.children[GROUP];assert len(c.objects)==1
 o=c.objects[NAME];assert o.visible_get()and not o.hide_render and o.get(TAG)
 bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold and e.is_contiguous for e in bm.edges);vol=bm.calc_volume(signed=True);assert vol>0;bm.free()
 assert all(v.co.y-.03*v.co.x-26.18>0 for v in o.data.vertices)
 d=bpy.context.evaluated_depsgraph_get();n=0
 for x,y in probes():
  name,p=cast(s,d,x,y);assert name==NAME and abs(p.z-TOP)<.0001,(x,y,name,p);n+=1
 assert n==c['原物理支持']
 margin=0
 for x,y in tuple((x,301.20)for x in(-9,-6,0,8,16,24))+tuple((x,304.45)for x in(-9,-6,0,8,16,24))+(( -9.75,302.7),(25.35,302.7)):
  name,p=cast(s,d,x,y);assert name!=NAME and name==GROUND,(x,y,name,p);margin+=1
 def bounds(o,M=None):
  q=[(M or o.matrix_world)@Vector(x)for x in o.bound_box]
  return [(min(v[k]for v in q),max(v[k]for v in q))for k in range(3)]
 def near(a,b):return all(t[0]<=u[1]+.0001 and u[0]<=t[1]+.0001 for t,u in zip(a,b))
 def tree(o,M=None):return BVHTree.FromPolygons([(M or o.matrix_world)@v.co for v in o.data.vertices],[tuple(f.vertices)for f in o.data.polygons])
 t=tree(o);bb=bounds(o);hits=[];tested=0
 for p in s.objects:
  if p==o or p.type!='MESH' or p.hide_render or p.hide_viewport or not near(bb,bounds(p)):continue
  h=t.overlap(tree(p.evaluated_get(d)));tested+=1
  if h:hits.append((p.name,len(h)))
 assert len(hits)==1 and hits[0][0]==GROUND,hits
 instances=0
 for inst in d.object_instances:
  q=inst.object
  if not inst.is_instance or q.type!='MESH' or not near(bb,bounds(q,inst.matrix_world)):continue
  assert not t.overlap(tree(q,inst.matrix_world)),q.name;instances+=1
 return {'editable_meshes':1,'model_area_m2':round(vol/(TOP-BASE),3),'prior_ground_rays':n,'new_surface_rays':n,'outside_margin_rays':margin,'old_bvh_tested':tested,'old_terrain_contacts':hits[0][1],'nearby_instances':instances}
