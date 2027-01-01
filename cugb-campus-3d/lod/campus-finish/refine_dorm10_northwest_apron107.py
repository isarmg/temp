"""B015 northwest forecourt: directly visible warm brick apron reaching old road, with real tree openings."""
import bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_dorm9_se_lower2025 import satellite_overlay
GROUP='学10西北翼107 · 暖砖前坪'
TAG='学10西北翼107暖砖前坪'
P1='https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820826/imgs/mobile_f.jpg'
P2='https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820825/imgs/mobile_r.jpg'
P3='https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820825/imgs/mobile_b.jpg'
ROOT='B015 · 学10楼 · w244249226';ROAD='residential · w544569994';GROUND='OSM 校园地表';TREE='学10银杏 · 原生树干';FOOT='北面深蓝灰板石勒脚.001'
A=Vector((-93.836,144.680,0));B=Vector((-63.990,145.525,0));T=(B-A).normalized();Z=Vector((0,0,1));N=Z.cross(T)
S0,S1=.38,28.0;D0=.215;TOP=.085;BASE=-.021
SX=(S0,2.60,3.70,7.52,8.62,S1);DY=(D0,3.73,4.85)
def w(s,d,z):return A+s*T+d*N+z*Z
def bvh(o,dg):
 eo=o.evaluated_get(dg);return BVHTree.FromPolygons([eo.matrix_world@v.co for v in eo.data.vertices],[tuple(p.vertices)for p in eo.data.polygons],all_triangles=False)
def local(p):return ((p-A).dot(T),(p-A).dot(N))
def road_limit(scene,s):
 o=scene.objects[ROAD];v=[local(o.matrix_world@p.co) for p in o.data.vertices];ds=[]
 for e in o.data.edges:
  a,b=(v[i] for i in e.vertices)
  if (a[0]<=s<=b[0] or b[0]<=s<=a[0]) and abs(a[0]-b[0])>1e-7:
   d=a[1]+(s-a[0])*(b[1]-a[1])/(b[0]-a[0])
   if 7<d<14:ds.append(d)
 assert ds and 8.3<min(ds)<8.9,(s,ds)
 return min(ds)-.004
def geom(scene):
 # Shared planar grid with two complete unpaved 1.1x1.12 m openings.
 coords=[];faces=[];index={};counts={}
 def at(s,d,z):
  key=(s,d,z)
  if key not in index:index[key]=len(coords);coords.append(w(s,d,z))
  return index[key]
 def d(i,s):return DY[i] if i<len(DY) else road_limit(scene,s)
 for i,(a,b) in enumerate(zip(SX,SX[1:])):
  for j in range(3):
   if j==1 and i in (1,3):continue
   xy=((a,d(j,a)),(b,d(j,b)),(b,d(j+1,b)),(a,d(j+1,a)))
   bot=[at(*p,BASE)for p in xy];top=[at(*p,TOP)for p in xy]
   faces.extend((tuple(reversed(bot)),tuple(top)))
   for k in range(4):
    u,v=bot[k],bot[(k+1)%4];key=tuple(sorted((u,v)))
    if key in counts:counts[key]=None
    else:counts[key]=(u,v,top[(k+1)%4],top[k])
 faces.extend(q for q in counts.values()if q is not None)
 return coords,faces
def material():
 m=bpy.data.materials.new(GROUP+' · 暖灰小砖');m.diffuse_color=(.42,.40,.37,1);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links
 p=n.get('Principled BSDF');p.inputs['Roughness'].default_value=.88
 b=n.new('ShaderNodeTexBrick');b.offset=.5;b.offset_frequency=2;b.inputs['Scale'].default_value=1.;b.inputs['Brick Width'].default_value=.21;b.inputs['Row Height'].default_value=.105
 b.inputs['Color1'].default_value=(.46,.43,.39,1);b.inputs['Color2'].default_value=(.39,.37,.34,1);b.inputs['Mortar'].default_value=(.28,.27,.25,1);b.inputs['Mortar Size'].default_value=.002;b.inputs['Mortar Smooth'].default_value=.001
 uv=n.new('ShaderNodeUVMap');uv.uv_map='前坪米制砖轴';l.new(uv.outputs['UV'],b.inputs['Vector']);l.new(b.outputs['Color'],p.inputs['Base Color']);return m
def pre(scene):
 root=scene.objects[ROOT];assert (root.get('档案编号'),root.get('地图ID'))==('B015','w244249226') and len(root.data.vertices)==24
 for p in (A,B):assert min((Vector((q.x,q.y,0))-p).length for q in [root.matrix_world@v.co for v in root.data.vertices])<.002
 dg=bpy.context.evaluated_depsgraph_get();ground=bvh(scene.objects[GROUND],dg);road=bvh(scene.objects[ROAD],dg);foot=bvh(scene.objects[FOOT],dg);n=0
 for s in (S0+.05,1.5,5.2,10,15,20,25,S1-.05):
  edge=road_limit(scene,s)
  for d in (.24,1.5,3.5,5.0,edge-.06):
   p=ground.ray_cast(w(s,d,.4),-Z,1)[0];assert p is not None and abs(p.z+.02)<.001
   assert road.ray_cast(w(s,d,.3),-Z,.7)[0] is None
   n+=2
  p=road.ray_cast(w(s,edge+.02,.3),-Z,.7)[0];assert p is not None and abs(p.z-.05232)<.001
  p=foot.ray_cast(w(s,.42,.06),-N,.5)[0];assert p is not None and .19<local(p)[1]<.215,(s,p)
  n+=2
 # Confirm the exact existing two modeled roots, not invented trees.
 tree=scene.objects[TREE];pts=[local(tree.matrix_world@v.co) for v in tree.data.vertices if (tree.matrix_world@v.co).z<.10 and S0<local(tree.matrix_world@v.co)[0]<S1]
 assert len(pts)==18 and sum(2.60<s<3.70 and 3.73<d<4.85 for s,d in pts)==9 and sum(7.52<s<8.62 and 3.73<d<4.85 for s,d in pts)==9
 return n
def apply(scene):
 assert not bpy.data.collections.get(GROUP);pre(scene);c=bpy.data.collections.new(GROUP);scene.collection.children.link(c);c['来源']=P1+' ; '+P2+' ; '+P3;c['范围']='西北翼暖砖前坪，按旧墙、旧道路真实边界及两棵既有树根估配；两个完整露土孔，不动树、墙、路，不确定附加临时房不建。'
 v,f=geom(scene);m=bpy.data.meshes.new(GROUP+' · 闭合前坪');m.from_pydata(v,[],f);m.update();o=bpy.data.objects.new(m.name,m);c.objects.link(o);o[TAG]=True;m.materials.append(material());uv=m.uv_layers.new(name='前坪米制砖轴')
 for p in m.polygons:
  for i in p.loop_indices:uv.data[i].uv=local(m.vertices[m.loops[i].vertex_index].co)
 bpy.context.view_layer.update();return check(scene)
def check(scene):
 nr=pre(scene);c=scene.collection.children[GROUP];assert len(c.objects)==1;o=c.objects[0];assert o[TAG] and not o.hide_render and not o.hide_viewport
 v,f=geom(scene);assert len(o.data.vertices)==len(v) and len(o.data.polygons)==len(f) and all((o.matrix_world@p.co-q).length<.00008 for p,q in zip(o.data.vertices,v))
 bm=bmesh.new();bm.from_mesh(o.data)
 try:
  assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>20
  volume=bm.calc_volume(signed=True)
 finally:bm.free()
 dg=bpy.context.evaluated_depsgraph_get();new=bvh(o,dg);nr2=0
 for s in (S0+.05,1.5,2.75,3.4,5.2,7.7,8.4,10,15,20,25,S1-.05):
  for d in (.24,1.5,3.5,4.25,5.0,7,road_limit(scene,s)-.06):
   p=new.ray_cast(w(s,d,.3),-Z,.7)[0]
   if ((2.60<s<3.70 or 7.52<s<8.62) and 3.73<d<4.85):assert p is None
   else:assert p is not None and abs(p.z-TOP)<.0001
   nr2+=1
  assert new.ray_cast(w(s,road_limit(scene,s)+.010,.3),-Z,.7)[0] is None;nr2+=1
 for s in (3.148,8.071):
  for ds in (-.4,0,.4):
   for d in (3.85,4.28,4.72):assert new.ray_cast(w(s+ds,d,.3),-Z,.7)[0] is None;nr2+=1
 lo=[min(p[i]for p in v)for i in range(3)];hi=[max(p[i]for p in v)for i in range(3)];nc=0
 for old in scene.objects:
  if old==o or old.type!='MESH' or old.hide_render or old.hide_viewport:continue
  bb=[old.matrix_world@Vector(x) for x in old.bound_box]
  if any(max(p[i]for p in bb)<lo[i]-1e-4 or min(p[i]for p in bb)>hi[i]+1e-4 for i in range(3)):continue
  if old.name=='S2B_50TMK_20260923_0_L2A' and satellite_overlay(old):continue
  hits=new.overlap(bvh(old,dg))
  if old.name==GROUND:assert hits
  else:assert not hits,(old.name,len(hits))
  nc+=1
 return {'new_meshes':1,'tree_pits_open':2,'actual_old_grade_and_join_rays':nr,'new_apron_and_void_rays':nr2,'local_bvh_neighbor_checks':nc,'area_m2':round(volume/(TOP-BASE),2),'existing_road_and_trees_preserved':True}
