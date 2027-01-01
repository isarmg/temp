"""B015 northeast wing forecourt: actual 2022/2023 brick space and six existing root openings."""
import bpy,bmesh,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_dorm9_se_lower2025 import satellite_overlay
GROUP='学10东北翼114 · 连续暖砖前坪与入口接道'
TAG='学10东北翼114前坪'
P1='https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820833/imgs/mobile_f.jpg'
P2='https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820832/imgs/mobile_r.jpg'
P3='https://www.cugb.edu.cn/jdxw/42595.jhtml'
P4='https://www.cugb.edu.cn/u/cms/www/202204/08171957i71g.jpg'
P5='https://www.cugb.edu.cn/u/cms/www/202204/08172027ttg4.jpg'
ROOT='B015 · 学10楼 · w244249226';GROUND='OSM 校园地表';ROAD='residential · w544569994';PATH='学9／学15西侧 · 连续灰石步道与两个支口';TREE='学10银杏 · 原生树干';STEP='B015 东端113 · 首层入口宽阶';FOOT='北面深蓝灰板石勒脚'
C=Vector((33.333,146.770,0));B=Vector((2.676,145.897,0));U=(B-C).normalized();Z=Vector((0,0,1));N=U.cross(Z)
BASE=-.021;TOP=.085;S0=.22;S1=29.45;D0=.215;EAST_IN=-2.235
CENTERS=(3.1835,8.07475,12.9161,17.8074,22.68865,27.58)
HOLES=tuple((s-.55,s+.55,4.38,5.62)for s in CENTERS)
def w(s,d,z):return C+s*U+d*N+Z*z
def local(p):return ((p-C).dot(U),(p-C).dot(N))
def bvh(o,dg):
 eo=o.evaluated_get(dg);return BVHTree.FromPolygons([eo.matrix_world@v.co for v in eo.data.vertices],[tuple(p.vertices)for p in eo.data.polygons],all_triangles=False)
def intersections(scene,n,axis,q,a0,b0):
 o=scene.objects[n];v=[local(o.matrix_world@p.co)for p in o.data.vertices];out=[]
 for e in o.data.edges:
  a,b=(v[i]for i in e.vertices)
  if (a[axis]<=q<=b[axis] or b[axis]<=q<=a[axis]) and abs(a[axis]-b[axis])>1e-7:
   t=(q-a[axis])/(b[axis]-a[axis]);z=a[1-axis]+t*(b[1-axis]-a[1-axis])
   if a0<z<b0:out.append(z)
 assert out,(n,q)
 return out
def road_end(scene,s):
 q=min(intersections(scene,ROAD,0,s,7,14));assert 8.9<q<9.4;return q-.005
def path_edge(scene,d):
 q=max(intersections(scene,PATH,1,d,-7,-4));assert -4.8<q<-4.3;return q+.005
def grid(scene):
 # One welded closed solid with six independent full-depth unpaved holes.
 sx=(S0,)+tuple(x for a,b,d,e in HOLES for x in(a,b))+(S1,)
 ds=(D0,4.38,5.62)
 coords=[];faces=[];index={};counts={}
 def at(s,d,z):
  key=(s,d,z)
  if key not in index:index[key]=len(coords);coords.append(w(s,d,z))
  return index[key]
 def d(i,s):return ds[i] if i<len(ds) else road_end(scene,s)
 for i,(a,b)in enumerate(zip(sx,sx[1:])):
  for j in range(3):
   if j==1 and i%2==1:continue
   xy=((a,d(j,a)),(b,d(j,b)),(b,d(j+1,b)),(a,d(j+1,a)))
   bot=[at(*p,BASE)for p in xy];top=[at(*p,TOP)for p in xy];faces.extend((tuple(bot),tuple(reversed(top))))
   for k in range(4):
    u,v=bot[k],bot[(k+1)%4];key=tuple(sorted((u,v)))
    if key in counts:counts[key]=None
    else:counts[key]=(v,u,top[k],top[(k+1)%4])
 faces.extend(q for q in counts.values()if q is not None)
 return coords,faces
def poly_geom(p,t=TOP):
 n=len(p);v=[w(s,d,z)for z in(BASE,t)for s,d in p];f=[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]
 for i in range(n):
  j=(i+1)%n;f.append((j,i,n+i,n+j))
 return v,f
def corner(scene):
 # Independent north/east corner patch; exact closest old path side.
 # The endpoint is the numerical intersection of old model road and path edges.
 d=9.
 for _ in range(12):d=road_end(scene,path_edge(scene,d))
 a=path_edge(scene,d)
 return poly_geom(((path_edge(scene,D0),D0),(S0-.004,D0),(S0-.004,road_end(scene,S0-.004)),(a,d)))
def access(scene):
 # Existing step/stone planters remain physically clear. Only the broad
 # approach in front of their outermost extents is surfaced.
 lo,hi=-8.40,D0-.003
 return poly_geom(((path_edge(scene,lo),lo),(EAST_IN,lo),(EAST_IN,hi),(path_edge(scene,hi),hi)),.082)
def material():
 m=bpy.data.materials.new(GROUP+' · 暖灰错缝小砖');m.diffuse_color=(.45,.42,.37,1);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;p=n.get('Principled BSDF');p.inputs['Roughness'].default_value=.87
 b=n.new('ShaderNodeTexBrick');b.offset=.5;b.offset_frequency=2;b.inputs['Scale'].default_value=1.;b.inputs['Brick Width'].default_value=.21;b.inputs['Row Height'].default_value=.105
 b.inputs['Color1'].default_value=(.46,.43,.39,1);b.inputs['Color2'].default_value=(.40,.38,.34,1);b.inputs['Mortar'].default_value=(.28,.27,.25,1);b.inputs['Mortar Size'].default_value=.002;b.inputs['Mortar Smooth'].default_value=.001
 uv=n.new('ShaderNodeUVMap');uv.uv_map='前坪米制砖轴';l.new(uv.outputs['UV'],b.inputs['Vector']);l.new(b.outputs['Color'],p.inputs['Base Color']);return m
def pre(scene):
 root=scene.objects[ROOT];assert (root.get('档案编号'),root.get('地图ID'))==('B015','w244249226') and len(root.data.vertices)==24
 for p in(C,B):assert min((Vector((q.x,q.y,0))-p).length for q in [root.matrix_world@v.co for v in root.data.vertices])<.002
 dg=bpy.context.evaluated_depsgraph_get();ground=bvh(scene.objects[GROUND],dg);road=bvh(scene.objects[ROAD],dg);path=bvh(scene.objects[PATH],dg);foot=bvh(scene.objects[FOOT],dg);n=0
 for s in(.30,1.5,5.,10.,15.,20.,25.,29.3):
  end=road_end(scene,s)
  for d in(.24,1.5,3.7,6.5,end-.06):
   p=ground.ray_cast(w(s,d,.4),-Z,1)[0];assert p is not None and abs(p.z+.02)<.001
   assert road.ray_cast(w(s,d,.3),-Z,.7)[0]is None;n+=2
  p=road.ray_cast(w(s,end+.02,.3),-Z,.7)[0];assert p is not None and abs(p.z-.05232)<.001
  p=foot.ray_cast(w(s,.35,.06),-N,.45)[0];assert p is not None and .09<local(p)[1]<.215,(s,p)
  n+=2
 for d in(-8,-6,-4,-2,0.,.4,2.,4.,6.,8.):
  e=path_edge(scene,d);p=path.ray_cast(w(e-.014,d,.3),-Z,.7)[0];assert p is not None and abs(p.z-.082)<.002
  p=ground.ray_cast(w(e+.08,d,.3),-Z,.7)[0];assert p is not None and abs(p.z+.02)<.001
  n+=2
 # Exactly six existing root rings, each in one dedicated opening. No new trees.
 o=scene.objects[TREE];roots=[local(o.matrix_world@v.co)for v in o.data.vertices if (o.matrix_world@v.co).z<.1 and S0<local(o.matrix_world@v.co)[0]<S1]
 assert len(roots)==54
 for a,b,d,e in HOLES:assert sum(a<s<b and d<y<e for s,y in roots)==9
 return n
def apply(scene):
 assert not bpy.data.collections.get(GROUP);pre(scene);c=bpy.data.collections.new(GROUP);scene.collection.children.link(c);c['来源']=' ; '.join((P1,P2,P3,P4,P5));c['范围']='学10东北翼暖砖前坪、东北转角与东门阶前接道；六个既有树根留孔，原阶/双池/原地面与道路不动；以原模型为锚，非测绘。'
 m=material()
 for fn,label in((grid,'六树穴连续前坪'),(corner,'东北角接坪'),(access,'东门阶前接道')):
  v,f=fn(scene);me=bpy.data.meshes.new(GROUP+' · '+label);me.from_pydata(v,[],f);me.update();bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free();o=bpy.data.objects.new(me.name,me);c.objects.link(o);o[TAG]=label;me.materials.append(m)
  uv=me.uv_layers.new(name='前坪米制砖轴')
  for p in me.polygons:
   for i in p.loop_indices:uv.data[i].uv=local(me.vertices[me.loops[i].vertex_index].co)
 bpy.context.view_layer.update();return check(scene)
def check(scene):
 nr=pre(scene);c=scene.collection.children[GROUP];assert len(c.objects)==3
 dg=bpy.context.evaluated_depsgraph_get();ts=[];allv=[];areas=[];obs=[]
 for fn,label,top in((grid,'六树穴连续前坪',TOP),(corner,'东北角接坪',TOP),(access,'东门阶前接道',.082)):
  o=next(o for o in c.objects if o.get(TAG)==label);obs.append(o);v,f=fn(scene);assert not o.hide_render and not o.hide_viewport and len(o.data.vertices)==len(v) and all((o.matrix_world@p.co-q).length<.00008 for p,q in zip(o.data.vertices,v))
  bm=bmesh.new();bm.from_mesh(o.data)
  try:assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0;areas.append(bm.calc_volume(signed=True)/(top-BASE))
  finally:bm.free()
  ts.append(bvh(o,dg));allv+=v
 main,co,ent=ts;r=0
 for s in(.3,1.5,3.18,5.,8.07,10.,12.92,15.,17.81,20.,22.69,25.,27.58,29.3):
  for d in(.24,1.5,3.7,4.5,5.0,5.5,6.5,road_end(scene,s)-.06):
   p=main.ray_cast(w(s,d,.3),-Z,.7)[0]
   if any(a<s<b and x<d<y for a,b,x,y in HOLES):assert p is None
   else:assert p is not None and abs(p.z-TOP)<.0001
   r+=1
  assert main.ray_cast(w(s,road_end(scene,s)+.01,.3),-Z,.7)[0]is None;r+=1
 for s in CENTERS:
  for ds in(-.4,0,.4):
   for d in(4.49,5.,5.49):assert main.ray_cast(w(s+ds,d,.3),-Z,.7)[0]is None;r+=1
 for d,t,top in ((-8,ent,.082),(-6,ent,.082),(-4,ent,.082),(-2,ent,.082),(0,ent,.082),(.4,co,TOP),(2,co,TOP),(4,co,TOP),(6,co,TOP),(8,co,TOP)):
  e=path_edge(scene,d)
  for ds in(.02,.3,1.):
   p=t.ray_cast(w(e+ds,d,.3),-Z,.7)[0];assert p is not None and abs(p.z-top)<.001;r+=1
  assert t.ray_cast(w(e-.01,d,.3),-Z,.7)[0]is None;r+=1
 for d in(-8,-6,-4,-3):
  assert ent.ray_cast(w(-2.21,d,.3),-Z,.7)[0]is None;r+=1
 lo=[min(p[i]for p in allv)for i in range(3)];hi=[max(p[i]for p in allv)for i in range(3)];nc=0
 for old in scene.objects:
  if old in obs or old.type!='MESH' or old.hide_render or old.hide_viewport:continue
  bb=[old.matrix_world@Vector(p)for p in old.bound_box]
  if any(max(p[i]for p in bb)<lo[i]-1e-4 or min(p[i]for p in bb)>hi[i]+1e-4 for i in range(3)):continue
  if old.name=='S2B_50TMK_20260923_0_L2A' and satellite_overlay(old):continue
  t=bvh(old,dg);hits=[x.overlap(t)for x in ts]
  if old.name==GROUND:assert all(hits)
  else:assert not any(hits),(old.name,[len(k)for k in hits])
  nc+=1
 for i in range(3):
  for j in range(i):assert not ts[i].overlap(ts[j])
 return {'new_meshes':3,'tree_pits_open':6,'area_m2':round(sum(areas),2),'old_ground_wall_road_edge_rays':nr,'new_apron_and_void_rays':r,'local_bvh_neighbor_checks':nc,'original_step_and_planters_preserved':True}
