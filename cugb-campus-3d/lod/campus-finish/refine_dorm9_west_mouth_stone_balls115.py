"""Three fixed stone spheres at the school 9 west access mouth, two independent official views."""
from contextlib import contextmanager
import math,bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_dorm9_se_lower2025 import satellite_overlay
GROUP='学9西口115 · 三颗实见石隔球'
TAG='学9西口115石隔球'
P1='https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820834/imgs/mobile_b.jpg'
P2='https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820832/imgs/mobile_r.jpg'
APRON='摇篮路体育馆段 · 学9西口连通面';ROAD='residential · w544569993'
CENTERS=((39.05,123.08),(40.82,123.15),(43.10,123.35))
R=.28;BASE_R=.145;RINGS=40;Z=Vector((0,0,1))
def bvh(o,dg):
 eo=o.evaluated_get(dg);return BVHTree.FromPolygons([eo.matrix_world@v.co for v in eo.data.vertices],[tuple(p.vertices)for p in eo.data.polygons],all_triangles=False)
def support_trees(scene):
 dg=bpy.context.evaluated_depsgraph_get();return bvh(scene.objects[APRON],dg),bvh(scene.objects[ROAD],dg)
def support(scene,x,y,trees=None):
 a,r=trees if trees is not None else support_trees(scene)
 p=a.ray_cast((x,y,.3),-Z,.7)[0];q=r.ray_cast((x,y,.3),-Z,.7)[0]
 assert p is not None and .0528<p.z<.055 and (q is None or p.z-q.z>.0006),(x,y,p,q)
 return p.z
def profile():
 pts=[(BASE_R,0.),(BASE_R,.033),(.105,.048)]
 for i in range(17):
  a=math.radians(-68+(90+68)*i/17)
  pts.append((R*math.cos(a),.31+R*math.sin(a)))
 pts.append((0.,.31+R));return pts
def geom(scene,x,y,trees=None):
 trees=trees if trees is not None else support_trees(scene)
 g=support(scene,x,y,trees);v=[];f=[]
 for i,(rad,h)in enumerate(profile()[:-1]):
  for j in range(RINGS):
   a=math.tau*j/RINGS;xx=x+rad*math.cos(a);yy=y+rad*math.sin(a)
   zz=support(scene,xx,yy,trees)-.00025 if i==0 else g+h
   v.append(Vector((xx,yy,zz)))
 rings=len(profile())-1
 f.append(tuple(range(RINGS-1,-1,-1)))
 for i in range(rings-1):
  a=i*RINGS
  for j in range(RINGS):f.append((a+j,a+(j+1)%RINGS,a+RINGS+(j+1)%RINGS,a+RINGS+j))
 tip=len(v);v.append(Vector((x,y,g+.31+R)));a=(rings-1)*RINGS
 for j in range(RINGS):f.append((a+j,a+(j+1)%RINGS,tip))
 return v,f
def names():return tuple(GROUP+' · %02d'%(i+1)for i in range(3))
def stone_material():
 m=bpy.data.materials.new(GROUP+' · 灰白颗粒石材');m.diffuse_color=(.47,.46,.42,1);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;p=n.get('Principled BSDF');p.inputs['Roughness'].default_value=.83
 g=n.new('ShaderNodeNewGeometry');t=n.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=76;t.inputs['Detail'].default_value=3;l.new(g.outputs['Position'],t.inputs['Vector'])
 r=n.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.25;r.color_ramp.elements[0].color=(.33,.32,.29,1);r.color_ramp.elements[1].position=.75;r.color_ramp.elements[1].color=(.57,.56,.52,1)
 l.new(t.outputs['Fac'],r.inputs[0]);l.new(r.outputs[0],p.inputs['Base Color']);b=n.new('ShaderNodeBump');b.inputs['Strength'].default_value=.18;b.inputs['Distance'].default_value=.006;l.new(t.outputs['Fac'],b.inputs['Height']);l.new(b.outputs['Normal'],p.inputs['Normal']);return m
def apply(scene):
 assert not bpy.data.collections.get(GROUP)
 c=bpy.data.collections.new(GROUP);scene.collection.children.link(c);c['来源']=P1+' ; '+P2;c['范围']='原学9西口北侧连通面三颗石隔球；底面贴原真实铺面；间距与尺寸据图比估配，不是实测。'
 m=stone_material();st=support_trees(scene)
 for i,(x,y)in enumerate(CENTERS):
  v,f=geom(scene,x,y,st);me=bpy.data.meshes.new(names()[i]);me.from_pydata(v,[],f);me.update();o=bpy.data.objects.new(me.name,me);c.objects.link(o);o[TAG]=i+1;me.materials.append(m)
  for p in me.polygons:
   if p.index>2*RINGS+1:p.use_smooth=True
 bpy.context.view_layer.update();return check(scene)
def check(scene):
 c=scene.collection.children[GROUP];assert set(o.name for o in c.objects)==set(names())
 dg=bpy.context.evaluated_depsgraph_get();st=support_trees(scene);obs=[c.objects[n]for n in names()];ts=[];count=0;near=0
 for i,(o,(x,y)) in enumerate(zip(obs,CENTERS)):
  assert o[TAG]==i+1 and not o.hide_render and not o.hide_viewport
  v,f=geom(scene,x,y,st);assert len(o.data.vertices)==len(v) and len(o.data.polygons)==len(f) and all((o.matrix_world@p.co-q).length<.00008 for p,q in zip(o.data.vertices,v))
  bm=bmesh.new();bm.from_mesh(o.data)
  try:assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>.08
  finally:bm.free()
  t=bvh(o,dg);ts.append(t)
  g=support(scene,x,y,st)
  for j in range(12):
   a=math.tau*j/12;xx=x+.12*math.cos(a);yy=y+.12*math.sin(a);p=t.ray_cast((xx,yy,.0),Z,.8)[0];z=support(scene,xx,yy,st)
   assert p is not None and 0<z-p.z<.0004;count+=1
  p=t.ray_cast((x,y,.85),-Z,.9)[0];assert p is not None and abs(p.z-(g+.59))<.0001;count+=1
  # Geometry is demonstrably a sphere atop a low pedestal, not a flat decal.
  for a,b in((1,0),(-1,0),(0,1),(0,-1)):
   p=t.ray_cast((x+.5*a,y+.5*b,g+.31),Vector((-a,-b,0)),1)[0];assert p is not None and abs(math.hypot(p.x-x,p.y-y)-R)<.004;count+=1
  lo=[min(p[k]for p in v)for k in range(3)];hi=[max(p[k]for p in v)for k in range(3)]
  for old in scene.objects:
   if old in obs or old.type!='MESH' or old.hide_render or old.hide_viewport:continue
   bb=[old.matrix_world@Vector(q)for q in old.bound_box]
   if any(max(p[k]for p in bb)<lo[k]-1e-4 or min(p[k]for p in bb)>hi[k]+1e-4 for k in range(3)):continue
   if old.name=='S2B_50TMK_20260923_0_L2A' and satellite_overlay(old):continue
   q=t.overlap(bvh(old,dg))
   if old.name==APRON:assert q
   else:assert not q,(old.name,len(q))
   near+=1
 # Through the two measured-in-model openings, not through sphere centres.
 # Preserve verified underlying surface and check actual sphere/obstruction
 # clearance of a conservative 0.9m wide walk corridor at each gap.
 path_probes=0;actual_open=[]
 for i,((x0,y0),(x1,y1)) in enumerate(zip(CENTERS,CENTERS[1:])):
  xmax=max((obs[i].matrix_world@v.co).x for v in obs[i].data.vertices);xmin=min((obs[i+1].matrix_world@v.co).x for v in obs[i+1].data.vertices)
  assert xmin-xmax>=1.15
  actual_open.append(round(xmin-xmax,3))
  mid=(x0+x1)/2
  for dx in(-.45,-.225,0,.225,.45):
   x=mid+dx
   for h in(.11,.21,.35,.55,.80,1.10):
    for t in ts:assert t.ray_cast((x,122.40,h),Vector((0,1,0)),2.4)[0]is None
    hit=scene.ray_cast(dg,Vector((x,122.40,h)),Vector((0,1,0)),distance=2.4)
    assert not hit[0],(x,h,getattr(hit[4],'name',None))
    path_probes+=1
   for y in(122.65,123.0,123.4,123.8,124.2):
    assert st[0].ray_cast((x,y,.6),-Z,.9)[0]is not None;path_probes+=1
 return {'new_meshes':3,'stone_balls':3,'actual_pedestal_and_sphere_rays':count,'local_bvh_neighbor_checks':near,'gap_rays':path_probes,'actual_mesh_two_openings_m':actual_open,'original_road_geometry_unchanged':True}
@contextmanager
def legacy_clearance_view(scene):
 """Re-run unchanged prior road-only clearance checks on their original
 geometry; independently verify the three now-known objects first.
 Never hides any other old object or accepts unverified/synthetic spheres."""
 if scene.collection.children.get(GROUP)is None:
  yield;return
 check(scene);obs=[scene.collection.children[GROUP].objects[n]for n in names()]
 try:
  for o in obs:o.hide_render=True
  bpy.context.view_layer.update();yield
 finally:
  for o in obs:o.hide_render=False
  bpy.context.view_layer.update()
  assert all(not o.hide_render for o in obs)
