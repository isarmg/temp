"""Visible north gym planted strip and stone path; exact old structure protected."""
import bpy,bmesh,math,hashlib,json,random,struct
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_scope_correction import inside
from refine_dorm9_se_lower2025 import satellite_overlay
from leiyuan_north_walk import polygon_solid
from build_east_gate import Batches,noise_mat

COL='B005体育馆 · 北厅东至梯前的实景绿带与石径'
GRASS='B005北墙 · 连续草带'
PATH='B005北墙 · 灰石连通步面'
HEDGE='B005北墙 · 低修剪绿篱'
ROOT='B005 · 地大体育馆 · w171762248'
OLD='体育馆北厅111 · 连续灰石前场'
EAST='B005东北梯前 · 连续暖灰石坪'
WALK='摇篮路体育馆段 · 体育馆侧沥青外步道'
GROUND='OSM 校园地表'
GRASS_OLD='路旁间断草带'
PIT='树池地块'
SOURCE='校方体育馆原照/u/cms/www/202008/18091831sqd4.png；独立2023全景111/63820830-l；113/f及116/r互证梯前相邻区域。视觉估配，不作测绘。'
XG0,XG1=-19.,6.
XP0,XP1=-21.96,16.64
TOP=.106
BOTTOM=-.021
def sig(o):
 h=hashlib.sha256()
 for v in o.data.vertices:h.update(struct.pack('<3f',*v.co))
 for p in o.data.polygons:h.update(struct.pack('<I',p.material_index));h.update(struct.pack('<I',len(p.vertices)));h.update(struct.pack('<'+'I'*len(p.vertices),*p.vertices))
 return [o.parent.name if o.parent else '',[round(q,6)for a in o.matrix_world for q in a],h.hexdigest(),[m.name for m in o.data.materials],o.hide_viewport,o.hide_render]
def edges(o,zmin=None):
 p=[o.matrix_world@v.co for v in o.data.vertices]
 return [(p[e.vertices[0]],p[e.vertices[1]])for e in o.data.edges if zmin is None or all(p[i].z>zmin for i in e.vertices)]
def at(e,x):
 return [a.y+(b.y-a.y)*(x-a.x)/(b.x-a.x)for a,b in e if abs(b.x-a.x)>1e-7 and min(a.x,b.x)-1e-6<=x<=max(a.x,b.x)+1e-6]
def geometry(s):
 root=s.objects[ROOT]
 assert root.get('档案编号')=='B005' and root.get('地图ID')=='w171762248'
 stair=s.objects['B005 · 实景东北梯 · 21级防滑石阶'];assert stair.parent==root
 assert 16.5<(stair.matrix_world@stair.data.vertices[0].co).x<16.7
 e=edges(root)
 wr=edges(s.objects[WALK],.09);ge=edges(s.objects[GRASS_OLD]);pe=edges(s.objects[PIT])
 def wall(x):return max(at(e,x))
 def lo(x):
  if x<XG0:return 105.08+(wall(XG0)+3.45-105.08)*(x-XP0)/(XG0-XP0)
  if x<=XG1:return wall(x)+3.45
  if x<8.15:return (wall(XG1)+3.45)+(109.40-(wall(XG1)+3.45))*(x-XG1)/(8.15-XG1)
  return 109.40
 def hi(x):
  ws=[y for y in at(wr,x)if 109.1<y<112.5];assert ws,x
  others=[y for k in(ge,pe)for y in at(k,x)if 109.1<y<min(ws)+.02]
  return min(ws+others)-.045
 # Sample actual old domain edges much more closely than the photo precision.
 xs=sorted(set([XP0,XP1,XG0,XG1,8.15]+[XP0+(XP1-XP0)*i/386 for i in range(1,386)]))
 # A conservative piecewise outer edge: never bridge a real old grass/tree-pit hole.
 ys=[hi(x)for x in xs]
 for i in range(1,len(xs)-1):ys[i]=min(ys[i-1],ys[i],ys[i+1]) if abs(ys[i]-ys[i-1])>.2 or abs(ys[i]-ys[i+1])>.2 else ys[i]
 assert all(y-lo(x)>.30 for x,y in zip(xs,ys)),[(x,y,lo(x))for x,y in zip(xs,ys) if y-lo(x)<=.30]
 pp=[(x,lo(x))for x in xs]+list(reversed(list(zip(xs,ys))))
 gp=[(XG0,wall(XG0)+.65),(XG1,wall(XG1)+.65),(XG1,wall(XG1)+3.45),(XG0,wall(XG0)+3.45)]
 assert all(inside(Vector((x,y,TOP))) for x,y in pp+gp)
 def hh(x):
  for a,b,ya,yb in zip(xs,xs[1:],ys,ys[1:]):
   if a-1e-7<=x<=b+1e-7:return ya+(yb-ya)*(x-a)/(b-a)
  raise RuntimeError(x)
 return pp,gp,wall,lo,hh
def cast(s,dg,x,y,z=.22,dist=.30):
 h,p,_,_,o,_=s.ray_cast(dg,Vector((x,y,z)),Vector((0,0,-1)),distance=dist)
 return (o.name,round(p.z,5))if h else None
def probes(wall,lo,hi):
 for j in range(200):
  x=XG0+(XG1-XG0)*(j+.5)/200
  for k in range(8):
   yield GRASS,x,wall(x)+.65+2.80*(k+.5)/8
 for j in range(308):
  x=XP0+(XP1-XP0)*(j+.5)/308
  for k in range(8):
   yield PATH,x,lo(x)+(hi(x)-lo(x))*(k+.5)/8
def world_bvh(o,dg=None):
 if dg is not None:
  eo=o.evaluated_get(dg)
  if eo.type!='MESH':return None
  m=eo.data;M=eo.matrix_world
 else:m=o.data;M=o.matrix_world
 if not m.polygons:return None
 return BVHTree.FromPolygons([M@p.co for p in m.vertices],[tuple(f.vertices)for f in m.polygons],all_triangles=False)
def bbs(o):
 v=[o.matrix_world@Vector(q)for q in o.bound_box]
 return [min(p[i]for p in v)for i in range(3)],[max(p[i]for p in v)for i in range(3)]
def neighbors(scene,dg,objs):
 ts=[(o,world_bvh(o))for o in objs];count=0
 # New grass/path/hedge geometry has actual bounds; exclude only known OSM
 # terrain and the exact validated hidden optical reference. Old instances
 # are also tested, rather than ignoring a generated foliage collection.
 for o in scene.objects:
  if o.type!='MESH' or o in objs or o.name==GROUND or o.hide_render or o.hide_viewport or o.hide_get():continue
  if o.name=='S2B_50TMK_20260923_0_L2A':assert satellite_overlay(o);continue
  a,b=bbs(o)
  if a[0]>XP1 or b[0]<XP0 or a[1]>112 or b[1]<104 or a[2]>.9 or b[2]<BOTTOM:continue
  tb=world_bvh(o,dg)
  if tb is None:continue
  for new,tr in ts:assert not tr.overlap(tb),(new.name,o.name)
  count+=1
 for inst in dg.object_instances:
  if not inst.is_instance or inst.object.type!='MESH':continue
  o=inst.object;v=[inst.matrix_world@Vector(q)for q in o.bound_box]
  if min(p.x for p in v)>XP1 or max(p.x for p in v)<XP0 or min(p.y for p in v)>112 or max(p.y for p in v)<104 or min(p.z for p in v)>.9 or max(p.z for p in v)<BOTTOM:continue
  if not o.data.polygons:continue
  tb=BVHTree.FromPolygons([inst.matrix_world@p.co for p in o.data.vertices],[tuple(f.vertices)for f in o.data.polygons],all_triangles=False)
  for new,tr in ts:assert not tr.overlap(tb),(new.name,o.name,'instance')
  count+=1
 return count
def strip_solid(c,poly,material):
 n=len(poly)//2;a=poly[:n];b=list(reversed(poly[n:]))
 v=[];f=[]
 for i,((x,y),(xx,yy))in enumerate(zip(a,b)):
  assert x==xx and yy-y>.30
  v.extend([(x,y,BOTTOM),(x,yy,BOTTOM),(x,yy,TOP),(x,y,TOP)])
  if i:
   j=4*(i-1);f.extend([(j,j+4,j+5,j+1),(j+1,j+5,j+6,j+2),(j+2,j+6,j+7,j+3),(j+3,j+7,j+4,j)])
 f.extend([(0,1,2,3),(4*n-1,4*n-2,4*n-3,4*n-4)])
 from leiyuan_north_walk import obj
 return obj(c,PATH,v,f,material)
def apply(s):
 assert COL not in bpy.data.collections
 pp,gp,wall,lo,hi=geometry(s);d=bpy.context.evaluated_depsgraph_get();q=list(probes(wall,lo,hi))
 for name,x,y in q:
  h=cast(s,d,x,y);assert h==(GROUND,-.02),(name,x,y,h)
 oldnames=[ROOT,OLD,EAST,WALK,GROUND,GRASS_OLD,PIT,'自然分枝树干','高大杨树 · 微弯树干','分段绿篱（非逐株定位）']
 oldnames += [o.name for o in s.objects if o.type=='MESH' and o.parent==s.objects[ROOT]]
 old={n:sig(s.objects[n])for n in oldnames}
 c=bpy.data.collections.new(COL);s.collection.children.link(c);c['实景']=SOURCE;c['原签名']=json.dumps(old,ensure_ascii=False);c['原支承']=len(q)
 grass=noise_mat('B005北墙 · 低草地观感','52723A','819A51',.9,16,180,.002)
 path=strip_solid(c,pp,s.objects[OLD].data.materials[0])
 g=polygon_solid(c,GRASS,gp,lambda x,y:TOP,BOTTOM,grass)
 # The photographic near-wall low clipped hedge is represented by
 # two small irregular foliage mesh aggregates, not invented tree counts.
 b=Batches(c);rng=random.Random(20270102)
 mat1=noise_mat('B005北墙 · 低篱暗绿叶','3D6A37','71934D',.91,19,180,.001)
 mat2=noise_mat('B005北墙 · 低篱浅绿叶','567C39','86A24D',.91,19,180,.001)
 for i in range(88):
  x=XG0+.28+(XG1-XG0-.56)*(i+.5)/88
  for j in range(2):
   y=wall(x)+1.15+(j-.5)*.34+rng.uniform(-.045,.045)
   b.ellipsoid(HEDGE,mat1,x,y,.31+rng.uniform(-.02,.02),.27,.29,.22,8,5)
   b.ellipsoid(HEDGE,mat2,x+rng.uniform(-.045,.045),y,.51+rng.uniform(-.025,.025),.25,.27,.19,8,5)
 hedges=b.flush()
 for o in hedges:
  bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free()
 bpy.context.view_layer.update()
 return check(s)
def check(s):
 c=bpy.data.collections[COL];assert c['实景']==SOURCE and len(c.objects)==4
 # The later, photographed southeast stair replaces a known schematic
 # set of 21 visible objects and masks only two lower window components.
 # Keep the original north-grass signature checks strict: first certify
 # the exact active correction, restore only its historical state for the
 # stored signatures, and restore the current scene in all cases.
 old=json.loads(c['原签名'])
 from refine_gym_southeast_stair_maker import GROUP as se_group, LEGACY as se_legacy, WINDOWS as se_windows, check as check_se, set_active as set_se_active
 if s.collection.children.get(se_group):
  assert all(n in old for n in se_legacy+se_windows)
  check_se(s)
  set_se_active(s,False)
  try:
   for n,v in old.items():assert sig(s.objects[n])==v,n
  finally:
   set_se_active(s,True)
 else:
  for n,v in old.items():assert sig(s.objects[n])==v,n
 # Every old north geometry, clearance and physical ray below is run in
 # the actual current scene, never in the temporarily restored state.
 pp,gp,wall,lo,hi=geometry(s);d=bpy.context.evaluated_depsgraph_get();p=c.objects[PATH];g=c.objects[GRASS]
 assert p.data.materials[0]==s.objects[OLD].data.materials[0]
 vols={}
 for o in c.objects:
  assert o.type=='MESH' and not o.hide_render and not o.library
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges),o.name
  vol=bm.calc_volume(signed=True);assert vol>0,o.name;vols[o.name]=vol;bm.free()
 count=neighbors(s,d,list(c.objects))
 q=list(probes(wall,lo,hi));assert len(q)==c['原支承']
 gb=world_bvh(g);rooted=0
 for name,x,y in q:
  h=cast(s,d,x,y,z=TOP+.001,dist=.15)
  if name==GRASS and h and h[0] in c.objects and h[0].startswith(HEDGE):
   # A real low foliage mesh touches its own grass bed; check the actual
   # bed top directly here. No external or old occluder is accepted.
   assert abs(h[1]-TOP)<.002,(x,y,h)
   pos,_,_,_=gb.ray_cast(Vector((x,y,TOP+.01)),Vector((0,0,-1)),.15)
   assert pos and abs(pos.z-TOP)<.0001,(x,y,pos);rooted+=1
  else:assert h==(name,TOP),(name,x,y,h)
 for j in range(100):
  x=XG0+.28+(XG1-XG0-.56)*(j+.5)/100;y=wall(x)+1.15
  h=cast(s,d,x,y,z=.90,dist=.8);assert h and h[0].startswith(HEDGE) and .48<h[1]<.73,(x,y,h)
 r={'grass_m2':vols[GRASS]/(TOP-BOTTOM),'path_m2':vols[PATH]/(TOP-BOTTOM),'ground_support':len(q),'new_surface':len(q),'hedge_rays':100,'rooted_foliage_bed_rays':rooted,'old_meshes':len(json.loads(c['原签名'])),'old_bvh_or_instance':count}
 print(r,flush=True);return r
