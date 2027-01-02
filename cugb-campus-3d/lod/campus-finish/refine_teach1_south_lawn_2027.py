"""Photographed patchy grass/soil between B007 south drip edge and Miaoyuan north walk."""
import bpy,bmesh,json,hashlib,struct
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_scope_correction import inside
from refine_dorm9_se_lower2025 import satellite_overlay
COL='B007教1 · 淼园北步道与南墙间实景草带'
NAME='B007南墙 · 稀疏草土连续地表'
ROOT='B007 · 教1楼 · w171762553'
DRIP='立面脚窄灰石散水带'
WALK='淼园北缘 · 连续石板步道'
EDGE='淼园北缘 · 楼侧平石边带'
GROUND='OSM 校园地表'
PARK='花园 · 原边界草皮'
SRC='校方2023全景070/f,r与独立069/b；071/r只确认西入口，不扩建停车；四期Wayback确认同址植被/建筑拓扑，边界依旧实体视觉估配。'
X0,X1=374.,405.
TOP=.023
BOTTOM=-.021

def sig(o):
 h=hashlib.sha256()
 for v in o.data.vertices:h.update(struct.pack('<3f',*v.co))
 for f in o.data.polygons:h.update(struct.pack('<II',f.material_index,len(f.vertices)));h.update(struct.pack('<'+'I'*len(f.vertices),*f.vertices))
 return [o.parent.name if o.parent else '',[round(x,6)for r in o.matrix_world for x in r],h.hexdigest(),[m.name for m in o.data.materials],o.hide_viewport,o.hide_render]
def ed(o,z):
 v=[o.matrix_world@p.co for p in o.data.vertices]
 return [(v[e.vertices[0]],v[e.vertices[1]])for e in o.data.edges if all(v[i].z>z for i in e.vertices)]
def at(e,x):
 return [a.y+(b.y-a.y)*(x-a.x)/(b.x-a.x)for a,b in e if abs(b.x-a.x)>1e-7 and min(a.x,b.x)-1e-6<=x<=max(a.x,b.x)+1e-6]
def geom(s):
 r=s.objects[ROOT];d=s.objects[DRIP];assert r.get('档案编号')=='B007' and r.get('地图ID')=='w171762553' and d.parent==r
 assert 280.74<(d.matrix_world@d.data.vertices[0].co).y<280.77
 walk=ed(s.objects[WALK],.04);edge=ed(s.objects[EDGE],.04);dr=ed(d,.10)
 def limits(x):
  a=max(at(walk,x)+at(edge,x))+.007;b=min(at(dr,x))-.008
  assert 2.5<b-a<5.5,(x,a,b)
  return a,b
 # Exact original mesh boundary breakpoints plus regular samples; remove
 # near-duplicate X values introduced by float32 world-coordinate copies.
 raw=sorted([X0,X1]+[X0+(X1-X0)*i/310 for i in range(1,310)]+[p.x for es in(walk,edge,dr)for e in es for p in e if X0+.003<p.x<X1-.003])
 xs=[]
 for x in raw:
  if not xs or x-xs[-1]>.003:xs.append(x)
 if xs[-1]<X1:xs[-1]=X1
 bb=[limits(x)for x in xs]
 assert all(inside(Vector((x,y,TOP)))for x,(a,b)in zip(xs,bb)for y in(a,b))
 def interp(x):
  for xa,xb,(a,b),(c,e)in zip(xs,xs[1:],bb,bb[1:]):
   if xa-1e-6<=x<=xb+1e-6:
    t=(x-xa)/(xb-xa);return a+(c-a)*t,b+(e-b)*t
  raise RuntimeError(x)
 return xs,bb,interp
def cast(s,d,x,y,z=.12):
 h,p,_,_,o,_=s.ray_cast(d,Vector((x,y,z)),Vector((0,0,-1)),distance=.30)
 return (o.name,round(p.z,5))if h else None
def probes(limits):
 for i in range(155):
  x=X0+(X1-X0)*(i+.5)/155;a,b=limits(x)
  for j in range(12):yield x,a+(b-a)*(j+.5)/12
def mat():
 m=bpy.data.materials.new('B007南墙 · 斑驳低草与可见裸土');m.diffuse_color=(.22,.25,.10,1);m.use_nodes=True
 t=m.node_tree;l=t.links;n=t.nodes
 g=n.new('ShaderNodeNewGeometry');tex=n.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=2.4;tex.inputs['Detail'].default_value=3.0
 l.new(g.outputs['Position'],tex.inputs['Vector'])
 ramp=n.new('ShaderNodeValToRGB');ramp.name='稀疏草土斑块（非现场覆盖率）';r=ramp.color_ramp;r.interpolation='EASE'
 r.elements[0].position=.27;r.elements[0].color=(.40,.32,.20,1);r.elements[1].position=.70;r.elements[1].color=(.07,.15,.028,1)
 for p,c in ((.40,(.30,.26,.14,1)),(.49,(.21,.27,.075,1)),(.58,(.12,.23,.045,1))):r.elements.new(p).color=c
 l.new(tex.outputs['Fac'],ramp.inputs[0]);p=n['Principled BSDF'];l.new(ramp.outputs[0],p.inputs['Base Color']);p.inputs['Roughness'].default_value=.94
 detail=n.new('ShaderNodeTexNoise');detail.inputs['Scale'].default_value=105.;detail.inputs['Detail'].default_value=2.
 l.new(g.outputs['Position'],detail.inputs['Vector']);bu=n.new('ShaderNodeBump');bu.inputs['Distance'].default_value=.0025;bu.inputs['Strength'].default_value=.27;l.new(detail.outputs['Fac'],bu.inputs['Height']);l.new(bu.outputs[0],p.inputs['Normal'])
 return m
def bv(o,dg=None):
 o=o.evaluated_get(dg)if dg is not None else o
 if not o.data.polygons:return None
 return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(f.vertices)for f in o.data.polygons],all_triangles=False)
def check_near(s,dg,o):
 tree=bv(o);count=0
 for old in s.objects:
  if old.type!='MESH' or old==o or old.name==GROUND or old.hide_render or old.hide_viewport or old.hide_get():continue
  if old.name=='S2B_50TMK_20260923_0_L2A':assert satellite_overlay(old);continue
  p=[old.matrix_world@Vector(q)for q in old.bound_box]
  if min(q.x for q in p)>X1 or max(q.x for q in p)<X0 or min(q.y for q in p)>283.5 or max(q.y for q in p)<276 or min(q.z for q in p)>TOP+.001 or max(q.z for q in p)<BOTTOM-.001:continue
  t=bv(old,dg)
  if t is not None:assert not tree.overlap(t),old.name;count+=1
 for inst in dg.object_instances:
  if not inst.is_instance or inst.object.type!='MESH':continue
  ob=inst.object;p=[inst.matrix_world@Vector(q)for q in ob.bound_box]
  if min(q.x for q in p)>X1 or max(q.x for q in p)<X0 or min(q.y for q in p)>283.5 or max(q.y for q in p)<276 or min(q.z for q in p)>TOP+.001 or max(q.z for q in p)<BOTTOM-.001 or not ob.data.polygons:continue
  t=BVHTree.FromPolygons([inst.matrix_world@v.co for v in ob.data.vertices],[tuple(f.vertices)for f in ob.data.polygons],all_triangles=False)
  assert not tree.overlap(t),(ob.name,'instance');count+=1
 return count
def apply(s):
 assert COL not in bpy.data.collections
 xs,bb,limits=geom(s);dg=bpy.context.evaluated_depsgraph_get();q=list(probes(limits))
 for x,y in q:assert cast(s,dg,x,y)==(GROUND,-.02),(x,y,cast(s,dg,x,y))
 protect=[ROOT,DRIP,WALK,EDGE,'淼园北缘 · 园侧平石边带',GROUND,PARK,'自然分枝树干','分段绿篱（非逐株定位）']
 protect +=[o.name for o in s.objects if o.type=='MESH' and o.parent==s.objects[ROOT]]
 old={n:sig(s.objects[n])for n in protect}
 v=[];f=[]
 for i,(x,(a,b))in enumerate(zip(xs,bb)):
  v.extend([(x,a,BOTTOM),(x,b,BOTTOM),(x,b,TOP),(x,a,TOP)])
  if i:
   j=4*(i-1);f.extend([(j,j+4,j+5,j+1),(j+1,j+5,j+6,j+2),(j+2,j+6,j+7,j+3),(j+3,j+7,j+4,j)])
 f.extend([(0,1,2,3),(4*len(xs)-1,4*len(xs)-2,4*len(xs)-3,4*len(xs)-4)])
 c=bpy.data.collections.new(COL);s.collection.children.link(c);c['实景']=SRC;c['原签名']=json.dumps(old,ensure_ascii=False);c['原承托']=len(q)
 m=bpy.data.meshes.new(NAME);m.from_pydata(v,[],f);m.update();assert not m.validate()
 bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(m);bm.free()
 o=bpy.data.objects.new(NAME,m);c.objects.link(o);o.data.materials.append(mat())
 bpy.context.view_layer.update()
 return check(s)
def check(s):
 c=bpy.data.collections[COL];o=c.objects[NAME];assert len(c.objects)==1 and c['实景']==SRC and not o.hide_render and not o.library
 for n,v in json.loads(c['原签名']).items():assert sig(s.objects[n])==v,n
 bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges);vol=bm.calc_volume(signed=True);assert vol>0;bm.free()
 xs,bb,limits=geom(s);dg=bpy.context.evaluated_depsgraph_get();q=list(probes(limits));assert len(q)==c['原承托']
 for x,y in q:assert cast(s,dg,x,y)==(NAME,TOP),(x,y,cast(s,dg,x,y))
 count=check_near(s,dg,o)
 # True new surface continuity and old edges remain independently observable.
 for i in range(62):
  x=X0+(X1-X0)*(i+.5)/62;a,b=limits(x)
  for y in(a+.025,b-.025):assert cast(s,dg,x,y)==(NAME,TOP),(x,y,cast(s,dg,x,y))
  for y,expect in((a-.065,(WALK,EDGE)),(b+.065,(DRIP,))):
   h=cast(s,dg,x,y,z=.20);assert h and h[0]in expect,(x,y,expect,h)
 r={'grass_area_m2':vol/(TOP-BOTTOM),'length_m':X1-X0,'old_ground':len(q),'new_surface':len(q),'edge_rays':248,'old_mesh_signatures':len(json.loads(c['原签名'])),'old_bvh_or_instance':count}
 print(r,flush=True);return r
