"""B016 north-west grass core and independently visible west straight curb.
Nominal model units, photo-fit only; no claimed surveyed outer boundary."""
import bpy,bmesh,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
GROUP='B016 · 图书馆 | 西北实见草面及短石缘'
TURF='B016西北 · 实见草面核区'; CURB='B016西北 · 可辨直线石缘'
TAG='B016 northwest backed grass core 2027'; GROUND='OSM 校园地表'
ROAD='service · w437731464'; ROOT='B016 · 中国地质图书馆 · w244249227'
SOURCE='002/b与独立001/f、003/f/r实见西北草坪和西侧连续绿地；002近照原五轴透视估配。仅复原内侧核区及可辨直段，不跨原路，不建立冲突北圆角。'
POLY=((219.65,214.95),(223.28,214.95),(223.28,216.25),(229.0,216.25),(229.0,220.1),(219.65,220.1))
EDGE=((219.46,215.25),(219.65,215.25),(219.65,219.95),(219.46,219.95))
BOT=-.0206;TOP=.031;CTOP=.095
def inside(p,x,y):
 return sum(1 for (ax,ay),(bx,by) in zip(p,p[1:]+p[:1]) if (ay>y)!=(by>y) and x<(bx-ax)*(y-ay)/(by-ay)+ax)%2==1
def probes(p):
 a,b=min(x for x,y in p),max(x for x,y in p);c,d=min(y for x,y in p),max(y for x,y in p)
 nx=max(2,math.ceil((b-a)/.2));ny=max(2,math.ceil((d-c)/.2))
 for j in range(nx):
  x=a+(b-a)*(j+.5)/nx
  for i in range(ny):
   y=c+(d-c)*(i+.5)/ny
   if inside(p,x,y):yield x,y
def cast(s,d,x,y,z=.16):
 h,p,n,_,o,_=s.ray_cast(d,Vector((x,y,z)),Vector((0,0,-1)),distance=.25)
 return o.name if h else None,p
def material(name,grass):
 m=bpy.data.materials.get(name)
 if m:return m
 m=bpy.data.materials.new(name);m.diffuse_color=(.15,.255,.07,1) if grass else (.46,.43,.37,1);m.use_nodes=True
 ns=m.node_tree.nodes;L=m.node_tree.links;q=ns.get('Principled BSDF');q.inputs['Roughness'].default_value=.91
 uv=ns.new('ShaderNodeTexCoord');n=ns.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=19. if grass else 26.
 n.inputs['Detail'].default_value=3
 c=ns.new('ShaderNodeValToRGB');c.color_ramp.elements[0].position=.12;c.color_ramp.elements[1].position=.87
 c.color_ramp.elements[0].color=(.052,.11,.023,1) if grass else (.29,.28,.25,1)
 c.color_ramp.elements[1].color=(.23,.36,.095,1) if grass else (.56,.53,.47,1)
 b=ns.new('ShaderNodeBump');b.inputs['Strength'].default_value=.22;b.inputs['Distance'].default_value=.009 if grass else .004
 L.new(uv.outputs['Object'],n.inputs['Vector']);L.new(n.outputs['Fac'],c.inputs[0]);L.new(c.outputs[0],q.inputs['Base Color']);L.new(n.outputs['Fac'],b.inputs['Height']);L.new(b.outputs[0],q.inputs['Normal'])
 return m
def slab(c,name,p,top,grass):
 n=len(p);vs=[(x,y,z)for z in (BOT,top)for x,y in p];fs=[tuple(range(n-1,-1,-1)),tuple(range(n,n*2))]+[(i,(i+1)%n,(i+1)%n+n,i+n)for i in range(n)]
 me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs);me.update();me.materials.append(material(name,grass))
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
 o=bpy.data.objects.new(name,me);c.objects.link(o);o[TAG]=True;o['依据']=SOURCE;return o
def clearance(s):
 root=s.objects[ROOT];assert root.get('档案编号')=='B016' and ROAD in s.objects
 # Preserve the north service road, original building, and exact old paving
 # untouched-east ray (x=218.30); never complete the conflicting north arc.
 assert min(x for x,y in POLY+EDGE)>218.3
 d=bpy.context.evaluated_depsgraph_get()
 for x in (220,222,224,226,228):
  name,p=cast(s,d,x,222,.16);assert name==ROAD,(x,name,p)
 return d
def apply(s):
 assert not s.collection.children.get(GROUP);d=clearance(s);ct=0
 for p in (POLY,EDGE):
  for x,y in probes(p):
   name,q=cast(s,d,x,y);assert name==GROUND and abs(q.z+.02)<.0001,(x,y,name,q);ct+=1
 c=bpy.data.collections.new(GROUP);s.collection.children.link(c);c['依据']=SOURCE;c['原真实支撑射线']=ct
 c['范围']='西北草面内核不代表完整边界；直向石缘来自002/b局部，北圆角与现有原路冲突故不画。其余草地、树、建筑及车路不改。'
 slab(c,TURF,POLY,TOP,True);slab(c,CURB,EDGE,CTOP,False);bpy.context.view_layer.update()
 return check(s)
def check(s):
 c=s.collection.children[GROUP];assert len(c.objects)==2;d=clearance(s)
 def bounds(o,M=None):
  q=[(M or o.matrix_world)@Vector(x)for x in o.bound_box]
  return [(min(p[k]for p in q),max(p[k]for p in q))for k in range(3)]
 def near(a,b):return all(t[0]<=u[1]+.0001 and u[0]<=t[1]+.0001 for t,u in zip(a,b))
 def tree(o,M=None):return BVHTree.FromPolygons([(M or o.matrix_world)@v.co for v in o.data.vertices],[tuple(f.vertices)for f in o.data.polygons])
 n=0;areas={};overlaps={};tested=0;instances=0
 for name,p,top in ((TURF,POLY,TOP),(CURB,EDGE,CTOP)):
  o=c.objects[name];assert o.visible_get() and not o.hide_render and o.get(TAG)
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold and e.is_contiguous for e in bm.edges);vol=bm.calc_volume(signed=True);bm.free();assert vol>0
  areas[name]=round(vol/(top-BOT),3)
  for x,y in probes(p):
   hit,q=cast(s,d,x,y);assert hit==name and abs(q.z-top)<.0001,(x,y,hit,q);n+=1
  bb=bounds(o);a=tree(o);hits=[]
  for old in s.objects:
   if old.get(TAG) or old.type!='MESH' or old.hide_render or old.hide_viewport or not near(bb,bounds(old)):continue
   h=a.overlap(tree(old.evaluated_get(d)));tested+=1
   if h:hits.append((old.name,len(h)))
  assert len(hits)==1 and hits[0][0]==GROUND,hits;overlaps[name]=hits[0][1]
  for inst in d.object_instances:
   old=inst.object
   if not inst.is_instance or old.type!='MESH' or not near(bb,bounds(old,inst.matrix_world)):continue
   assert not a.overlap(tree(old,inst.matrix_world)),old.name;instances+=1
 assert n==c['原真实支撑射线']
 margin=0
 for x,y in [(219.1,y)for y in (215.5,216.5,217.5,218.5,219.5)]+[(x,220.45)for x in (220.,222.,224.,226.,228.)]+[(x,222)for x in (220.,222.,224.,226.,228.)]:
  hit,q=cast(s,d,x,y);assert hit==(ROAD if y==222 else GROUND),(x,y,hit,q);margin+=1
 return {'editable_meshes':2,'grass_core_m2':areas[TURF],'straight_curb_m':round(areas[CURB]/.19,3),'prior_ground_rays':n,'new_surface_rays':n,'outside_margin_rays':margin,'old_bvh_tested':tested,'terrain_contacts':overlaps,'nearby_instances':instances}
