"""B015 east-end roadside lawn and its observed open low fence; no guessed whole perimeter."""
import bpy,bmesh,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_dorm9_se_lower2025 import satellite_overlay
GROUP='学10东南端113 · 矮栅草床'
TAG='学10东南端113草床'
SOURCE='校方113/6664805 r、115/6664803 b，独立机位；实见低草床、浅石缘、双横档木栅，局部影像估配非实测'
ROAD='摇篮路体育馆段 · 学10侧沥青外步道';OLDGREEN='路旁间断草带';GROUND='OSM 校园地表';PATH='学9／学15西侧 · 连续灰石步道与两个支口';ROOT='B015 · 学10楼 · w244249226'
X0,X1=24.,35.6
DEPTH=3.2;STONE=.16;BASE=-.0205;TOP=.115;STONE_TOP=.145;PITCH=.18
NAMES=tuple(GROUP+' · '+k for k in ('草面','低灰石缘','透空尖头木栅','双横档'))
Z=Vector((0,0,1))
def bvh(o,dg):
 e=o.evaluated_get(dg);return BVHTree.FromPolygons([e.matrix_world@v.co for v in e.data.vertices],[tuple(p.vertices) for p in e.data.polygons])
def old_edge(scene,x):
 o=scene.objects[ROAD];v=[o.matrix_world@q.co for q in o.data.vertices];hits=[]
 for e in o.data.edges:
  a,b=(v[i]for i in e.vertices)
  if min(a.x,b.x)<=x<=max(a.x,b.x) and abs(a.x-b.x)>1e-8:
   y=a.y+(b.y-a.y)*(x-a.x)/(b.x-a.x)
   if 121<y<124.5:hits.append(y)
 assert hits,('old sidewalk edge',x)
 y=max(hits);assert 122.4<y<124.2,(x,y)
 return y
def grass_edge(scene,x):
 o=scene.objects[OLDGREEN];v=[o.matrix_world@q.co for q in o.data.vertices];hits=[]
 for e in o.data.edges:
  a,b=(v[i]for i in e.vertices)
  if min(a.x,b.x)<=x<=max(a.x,b.x) and abs(a.x-b.x)>1e-8:
   y=a.y+(b.y-a.y)*(x-a.x)/(b.x-a.x)
   if 122<y<124.5:hits.append(y)
 assert hits,('old flat roadside lawn strip',x)
 return max(hits)
def edge(scene,x):
 # Preserve actual old flat terrain/grass and its small existing tree-pit:
 # the raised photographed bed begins just beyond their outer edges.
 return max(old_edge(scene,x),grass_edge(scene,x))+.004
def axis(scene):
 o=scene.objects[OLDGREEN];v=[o.matrix_world@q.co for q in o.data.vertices]
 return tuple(sorted({X0,X1,*[round(p.x,5) for p in v if X0<p.x<X1 and 122.7<p.y<124.2]}))
def p(scene,x,d,z):return Vector((x,edge(scene,x)+d,z))
def geometry(scene):
 xs=axis(scene);ys={x:edge(scene,x)for x in xs}
 turf=([],[]);curb=([],[]);pick=([],[]);rail=([],[])
 def solid(parts,poly,z0,z1):
  v,f=parts;k=len(v);n=len(poly);v.extend((x,y,z)for z in(z0,z1)for x,y in poly)
  f.extend((tuple(k+j for j in reversed(range(n))),tuple(k+n+j for j in range(n))))
  f.extend((k+j,k+(j+1)%n,k+n+(j+1)%n,k+n+j)for j in range(n))
 def strip(parts,a,b,lo,hi,z0,z1):
  coords=tuple(x for x in xs if a<x<b);xx=(a,*coords,b)
  poly=[(x,edge(scene,x)+lo)for x in xx]+[(x,edge(scene,x)+hi)for x in reversed(xx)]
  solid(parts,poly,z0,z1)
 strip(turf,X0,X1-STONE,STONE,DEPTH,BASE,TOP)
 strip(curb,X0,X1,0,STONE,BASE,STONE_TOP)
 strip(curb,X1-STONE,X1,STONE,DEPTH,BASE,STONE_TOP)
 # Rails follow the two evidenced runs, no fictitious hidden western or rear fence.
 for z in (.220,.337):
  strip(rail,X0+.02,X1-.05,.073,.107,z,z+.035)
  strip(rail,X1-.104,X1-.070,.16,DEPTH-.04,z,z+.035)
 def upright(x,y,side):
  v,f=pick;k=len(v);prof=((-0.032,STONE_TOP-.001),(.032,STONE_TOP-.001),(.032,.411),(0.,.445),(-.032,.411))
  for d in(-.021,.021):
   for a,z in prof:
    xx,yy=(x+a,y+d)if side==0 else(x+d,y+a)
    v.append((xx,yy,z))
  f.extend((tuple(k+i for i in reversed(range(5))),tuple(k+i+5 for i in range(5))))
  f.extend((k+i,k+(i+1)%5,k+(i+1)%5+5,k+i+5)for i in range(5))
 count=0;x=X0+.09
 while x<X1-.18:
  upright(x,edge(scene,x)+.09,0);count+=1;x+=PITCH
 d=.20
 while d<DEPTH-.06:
  upright(X1-.087,edge(scene,X1-.087)+d,1);count+=1;d+=PITCH
 return (turf,curb,pick,rail),count
def pre(scene):
 root=scene.objects[ROOT];assert root.get('档案编号')=='B015' and root.get('地图ID')=='w244249226'
 for q in ((33.645,135.823,.04),(1.698,134.916,.04)):
  assert min((root.matrix_world@v.co-Vector(q)).length for v in root.data.vertices)<.003
 dg=bpy.context.evaluated_depsgraph_get();ground=bvh(scene.objects[GROUND],dg);road=bvh(scene.objects[ROAD],dg);path=bvh(scene.objects[PATH],dg);n=0
 for i in range(24):
  x=X0+.08+(X1-X0-.16)*i/23
  for d in(.08,.4,1.2,2.6,3.15):
   q=p(scene,x,d,.5)
   h=ground.ray_cast(q,-Z,1)[0];assert h is not None and abs(h.z+.02)<.0001
   assert road.ray_cast(q,-Z,1)[0] is None and path.ray_cast(q,-Z,1)[0] is None;n+=3
  q=Vector((x,old_edge(scene,x)-.04,.5));assert road.ray_cast(q,-Z,1)[0] is not None;n+=1
 return n
def mat(n,rgb):
 m=bpy.data.materials.new(GROUP+' · '+n);m.diffuse_color=(*rgb,1);m.use_nodes=True
 b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*rgb,1);b.inputs['Roughness'].default_value=.88
 if n=='低草':
  t=m.node_tree.nodes.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=38.;r=m.node_tree.nodes.new('ShaderNodeValToRGB')
  r.color_ramp.elements[0].color=(.115,.18,.057,1);r.color_ramp.elements[1].color=(.25,.33,.099,1)
  m.node_tree.links.new(t.outputs['Fac'],r.inputs[0]);m.node_tree.links.new(r.outputs['Color'],b.inputs['Base Color'])
 return m
def apply(scene):
 assert not bpy.data.collections.get(GROUP);pre(scene)
 c=bpy.data.collections.new(GROUP);scene.collection.children.link(c);c['依据']=SOURCE;c['范围']='学10东南端靠原步道11.6m草床和两实见木栅边；西/北未核边不围栅，未测尺寸；不移动原路树'
 parts,count=geometry(scene);c['木栅竖件']=count
 materials=[mat('低草',(.18,.26,.075)),mat('浅灰石缘',(.43,.42,.39)),mat('深暖旧木',(.12,.087,.045))]
 for name,(v,f),m in zip(NAMES,parts,(materials[0],materials[1],materials[2],materials[2])):
  me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);me.update();bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free();me.update()
  o=bpy.data.objects.new(name,me);c.objects.link(o);me.materials.append(m);o[TAG]=True;o['依据']=SOURCE
 bpy.context.view_layer.update()
 return check(scene)
def check(scene):
 old=pre(scene);c=bpy.data.collections[GROUP];assert {o.name for o in c.objects}==set(NAMES)
 dg=bpy.context.evaluated_depsgraph_get();trees=[]
 for name in NAMES:
  o=scene.objects[name];assert o.get(TAG) and not o.hide_render
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0;bm.free();trees.append(bvh(o,dg))
 n=0
 for i in range(24):
  x=X0+.10+(X1-X0-.32)*i/23
  for d,z,j in ((.08,STONE_TOP,1),(.3,TOP,0),(1.7,TOP,0),(3.15,TOP,0)):
   h=trees[j].ray_cast(p(scene,x,d,.55),-Z,1)[0];assert h is not None and abs(h.z-z)<.00002;n+=1
  assert trees[0].ray_cast(p(scene,x,-.04,.55),-Z,1)[0] is None;n+=1
 x=X0+.09
 while x<X1-.18:
  h=trees[2].ray_cast(p(scene,x,.09,.55),-Z,1)[0];assert h is not None and abs(h.z-.445)<.00001
  assert trees[2].ray_cast(p(scene,x+.09,.09,.55),-Z,1)[0] is None;n+=2;x+=PITCH
 d=.20
 while d<DEPTH-.06:
  h=trees[2].ray_cast(p(scene,X1-.087,d,.55),-Z,1)[0];assert h is not None and abs(h.z-.445)<.00001;n+=1;d+=PITCH
 # Old physical terrain is intentional bottom support; exact authenticated remote-sensing plane is reference only.
 lo=(X0,min(edge(scene,X0),edge(scene,X1)),BASE);hi=(X1,max(edge(scene,X0),edge(scene,X1))+DEPTH,.445)
 collision=0
 for o in scene.objects:
  if o.type!='MESH' or o.get(TAG) or o.hide_render or o.hide_viewport or o.name==GROUND:continue
  bb=[o.matrix_world@Vector(q) for q in o.bound_box]
  if any(max(p[i]for p in bb)<lo[i] or min(p[i]for p in bb)>hi[i]for i in range(3)):continue
  if o.name=='S2B_50TMK_20260923_0_L2A':assert satellite_overlay(o);continue
  tree=bvh(o,dg)
  for t in trees:
   overlaps=t.overlap(tree);assert not overlaps,('old collision',o.name,len(overlaps));collision+=1
 return {'meshes':4,'visible_length_m':X1-X0,'nominal_depth_m':DEPTH,'pickets':c['木栅竖件'],'old_ground_road_rays':old,'new_geometry_rays':n,'old_physical_bvh':collision}
