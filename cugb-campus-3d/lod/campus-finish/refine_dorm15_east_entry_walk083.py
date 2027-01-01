"""Evidence-scoped grey paved entry connector from B026 east door to existing Zhongbei Road walk."""
import bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_dorm15_east_visible import A,T,N,_world,root_for,check as old_check
from refine_dorm9_se_lower2025 import satellite_overlay
GROUP='学15东门083 · 草坪横向入户步道'
TAG='学15东门083入户步道'
P1='https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820802/imgs/mobile_r.jpg'
P2='https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820803/imgs/mobile_b.jpg'
GRASS='西侧 · 树下疏草'; GROUND='OSM 校园地表'; SIDE='西侧 · 地面侧收口'; WALK='西侧 · 林下步道'
S0,S1=14.40,16.35; D0=.315; BASE=-.021
def dmax(s):return 11.75272-(s-15.375)*.03197-.003
def top(s,d):return .040+(.162-.040)*(d-D0)/(dmax(s)-D0)
def bvh(o,dg):
 eo=o.evaluated_get(dg); return BVHTree.FromPolygons([eo.matrix_world@v.co for v in eo.data.vertices],[tuple(p.vertices) for p in eo.data.polygons],all_triangles=False)
def geom():
 # quad is nonplanar by less than 0.0001m; explicit triangulated top ensures no ambiguous interpolation.
 vs=[_world(s,d,z) for zfun in (lambda s,d:BASE,top) for s,d in ((S0,D0),(S1,D0),(S1,dmax(S1)),(S0,dmax(S0))) for z in (zfun(s,d),)]
 fs=[(0,3,2,1),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6),(4,6,7)]
 return vs,fs
def mat():
 m=bpy.data.materials.new(GROUP+' · 灰色错缝砖材质');m.diffuse_color=(.43,.43,.40,1);m.use_nodes=True
 n=m.node_tree.nodes;l=m.node_tree.links;p=n.get('Principled BSDF');p.inputs['Roughness'].default_value=.82
 tex=n.new('ShaderNodeTexBrick');tex.offset=.5;tex.offset_frequency=2;tex.inputs['Scale'].default_value=1;tex.inputs['Brick Width'].default_value=.30;tex.inputs['Row Height'].default_value=.15
 tex.inputs['Mortar Size'].default_value=.003;tex.inputs['Mortar Smooth'].default_value=.001;tex.inputs['Color1'].default_value=(.43,.42,.40,1);tex.inputs['Color2'].default_value=(.35,.35,.34,1);tex.inputs['Mortar'].default_value=(.27,.27,.26,1)
 uv=n.new('ShaderNodeUVMap');uv.uv_map='米制门道砖轴';l.new(uv.outputs['UV'],tex.inputs['Vector']);l.new(tex.outputs['Color'],p.inputs['Base Color']);return m
def pre(scene):
 root_for(scene);old_check(scene)
 assert all(scene.objects.get(n) for n in (GRASS,GROUND,SIDE,WALK))
 dg=bpy.context.evaluated_depsgraph_get();g=bvh(scene.objects[GROUND],dg);grass=bvh(scene.objects[GRASS],dg);edge=bvh(scene.objects[SIDE],dg);walk=bvh(scene.objects[WALK],dg);rays=0
 for s in (S0+.04,14.8,15.375,15.9,S1-.04):
  for d in (.5,1.5,2.5,3.5,5.5,7.5,9.5,11.0):
   q=g.ray_cast(_world(s,d,.3),Vector((0,0,-1)),.8)[0];assert q is not None and abs(q.z+.02)<.002
   h=grass.ray_cast(_world(s,d,.3),Vector((0,0,-1)),.8)[0]
   if d>=3.5:assert h is not None and .022<h.z<.053 and top(s,d)>h.z+.02
   rays+=1
  p=edge.ray_cast(_world(s,9,.10),N,4)[0];assert p is not None and abs((p-A).dot(N)-dmax(s)-.003)<.00015,(s,p)
  p=walk.ray_cast(_world(s,dmax(s)+.15,.5),Vector((0,0,-1)),1)[0];assert p is not None and abs(p.z-.162)<.002,(s,p)
  rays+=2
 return rays
def apply(scene):
 assert not bpy.data.collections.get(GROUP);pre(scene)
 c=bpy.data.collections.new(GROUP);scene.collection.children.link(c);c['来源']=P1+' ; '+P2;c['范围']='唯一已核入户门外跨草带灰砖连路；坡度和宽度依现有门轴及原路边估配，非测绘。原草地下覆、原人行路不动。'
 v,f=geom();m=bpy.data.meshes.new(GROUP+' · 坡道实体');m.from_pydata(v,[],f);m.update();o=bpy.data.objects.new(m.name,m);c.objects.link(o);o[TAG]=True;m.materials.append(mat())
 uv=m.uv_layers.new(name='米制门道砖轴')
 for poly in m.polygons:
  for i in poly.loop_indices:
   p=m.vertices[m.loops[i].vertex_index].co;uv.data[i].uv=((p-A).dot(T),(p-A).dot(N))
 bpy.context.view_layer.update();return check(scene)
def check(scene):
 pre_rays=pre(scene);c=scene.collection.children[GROUP];assert len(c.objects)==1;o=c.objects[0];assert o[TAG] and not o.hide_render and not o.hide_viewport
 v,f=geom();assert len(o.data.vertices)==8 and len(o.data.polygons)==7 and all((o.matrix_world@x.co-y).length<.00008 for x,y in zip(o.data.vertices,v));assert o.data.uv_layers.get('米制门道砖轴')
 bm=bmesh.new();bm.from_mesh(o.data)
 try:assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0
 finally:bm.free()
 dg=bpy.context.evaluated_depsgraph_get();new=bvh(o,dg);rays=0
 for s in (S0+.03,14.8,15.375,15.9,S1-.03):
  for d in (.325,1,3,5,7,9,11,dmax(s)-.01):
   p=new.ray_cast(_world(s,d,.30),Vector((0,0,-1)),.5)[0];assert p is not None and abs(p.z-top(s,d))<.0005
   p=new.ray_cast(_world(s,d,-.10),Vector((0,0,1)),.4)[0];assert p is not None and abs(p.z-BASE)<.0001
   rays+=2
  for s2 in (S0-.01,S1+.01):
   p=new.ray_cast(_world(s2,5,.3),Vector((0,0,-1)),.5)[0];assert p is None;rays+=1
 lo=[min(p[i] for p in v) for i in range(3)];hi=[max(p[i] for p in v) for i in range(3)]
 tested=0;overlay=0
 for old in scene.objects:
  if old==o or old.type!='MESH' or old.hide_render or old.hide_viewport:continue
  bb=[old.matrix_world@Vector(x) for x in old.bound_box]
  if any(max(p[i] for p in bb)<lo[i]-1e-4 or min(p[i] for p in bb)>hi[i]+1e-4 for i in range(3)):continue
  if old.name=="S2B_50TMK_20260923_0_L2A" and satellite_overlay(old):overlay+=1;continue
  t=bvh(old,dg);over=new.overlap(t)
  if old.name in (GRASS,GROUND):
   # These two exact underlying old surfaces are intentionally below the walking top;
   # pre() verifies actual grade and upper clearance at a grid.
   assert over,(old.name,'expected buried surface intersection')
  else:assert not over,(old.name,len(over))
  tested+=1
 return {'new_meshes':1,'paved_connector_count':1,'length_m':round(dmax(15.375)-D0,3),'width_m':S1-S0,'old_grade_and_join_rays':pre_rays,'slab_rays':rays,'local_bvh_neighbor_checks':tested,'certified_reference_overlay':overlay,'unmodified_old_walk':True}
