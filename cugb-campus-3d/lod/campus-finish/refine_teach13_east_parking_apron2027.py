"""Visible asphalt apron on both sides of the B011 eastern road; no guessed parking layout."""
import bpy,bmesh,hashlib,json,struct
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_scope_correction import inside
from refine_dorm9_se_lower2025 import satellite_overlay

COL='B011教13东门 · 淼园西口实景沥青续面'
EAST='教13东侧 · 临淼园连续沥青铺面'
WEST='教13东侧 · 东门前坪至原车道短接'
ROOT='B011 · 综合教学楼（教13楼） · w244249221'
APRON='东侧入口局部灰石前场'
STAIR='东侧侧门 · 台阶'
ROAD='residential · w437731461'
PARK='花园 · 原边界草皮'
GROUND='OSM 校园地表'
SRC='校方2023学院路全景064/b,r与独立065/b,r：同一教13东门、淼园西口及连续沥青；只补真实空带，不猜标线精确位置、车位和车辆。'
BOUNDS={EAST:(235.,253.),WEST:(240.4,246.9)}
BOTTOM=-.028

def sig(o):
 h=hashlib.sha256()
 for v in o.data.vertices:h.update(struct.pack('<3f',*v.co))
 for f in o.data.polygons:h.update(struct.pack('<II',len(f.vertices),f.material_index));h.update(struct.pack('<'+'I'*len(f.vertices),*f.vertices))
 return [o.parent.name if o.parent else '',[round(x,6)for r in o.matrix_world for x in r],h.hexdigest(),[m.name for m in o.data.materials],o.hide_viewport,o.hide_render]
def ed(o,z=None):
 v=[o.matrix_world@q.co for q in o.data.vertices]
 return [(v[e.vertices[0]],v[e.vertices[1]])for e in o.data.edges if z is None or all(v[i].z>z for i in e.vertices)]
def at(e,y):
 return [a.x+(b.x-a.x)*(y-a.y)/(b.y-a.y)for a,b in e if abs(a.y-b.y)>1e-7 and min(a.y,b.y)-1e-6<=y<=max(a.y,b.y)+1e-6]
def context(s):
 root=s.objects[ROOT];ap=s.objects[APRON];st=s.objects[STAIR]
 assert root.get('档案编号')=='B011' and root.get('地图ID')=='w244249221' and ap.parent==root and st.parent==root
 assert len(ap.data.vertices)==8 and len(st.data.vertices)==38
 road=s.objects[ROAD];park=s.objects[PARK]
 rz=max((road.matrix_world@v.co).z for v in road.data.vertices)
 az=max((ap.matrix_world@v.co).z for v in ap.data.vertices)
 assert abs(rz-.05148)<.0001 and abs(az-.182)<.0001
 er,ep,ea=ed(road),ed(park),ed(ap,.10)
 def limits(name,y):
  r=at(er,y);assert r
  if name==EAST:a=max(r)+.006;b=min(at(ep,y))-.020;assert 10.5<b-a<11.4
  else:a=max(at(ea,y))+.006;b=min(r)-.006;assert 1.9<b-a<2.4
  return a,b
 def top(name,t):return rz if name==EAST else az+(rz-az)*t
 return limits,top,rz,az
def probes(limits):
 for name,(y0,y1)in BOUNDS.items():
  n=144 if name==EAST else 52
  for j in range(n):
   y=y0+(y1-y0)*(j+.5)/n;a,b=limits(name,y)
   for k in range(12):
    t=(k+.5)/12
    yield name,y,a+(b-a)*t,t
def cast(s,d,x,y,z=.23):
 h,p,_,_,o,_=s.ray_cast(d,Vector((x,y,z)),Vector((0,0,-1)),distance=.32)
 return (o.name,p.z)if h else None
def bv(o,dg=None):
 o=o.evaluated_get(dg)if dg is not None else o
 if not o.data.polygons:return None
 return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(f.vertices)for f in o.data.polygons],all_triangles=False)
def no_collision(s,d,objs):
 trees=[(o,bv(o))for o in objs];count=0
 for old in s.objects:
  if old.type!='MESH' or old in objs or old.name==GROUND or old.hide_viewport or old.hide_render or old.hide_get():continue
  if old.name=='S2B_50TMK_20260923_0_L2A':assert satellite_overlay(old);continue
  p=[old.matrix_world@Vector(q)for q in old.bound_box]
  if min(q.x for q in p)>358.6 or max(q.x for q in p)<340.1 or min(q.y for q in p)>253 or max(q.y for q in p)<235 or min(q.z for q in p)>.183 or max(q.z for q in p)<BOTTOM:continue
  t=bv(old,d)
  if t is None:continue
  for new,b in trees:assert not b.overlap(t),(new.name,old.name)
  count+=1
 for inst in d.object_instances:
  if not inst.is_instance or inst.object.type!='MESH':continue
  o=inst.object;p=[inst.matrix_world@Vector(q)for q in o.bound_box]
  if min(q.x for q in p)>358.6 or max(q.x for q in p)<340.1 or min(q.y for q in p)>253 or max(q.y for q in p)<235 or min(q.z for q in p)>.183 or max(q.z for q in p)<BOTTOM or not o.data.polygons:continue
  t=BVHTree.FromPolygons([inst.matrix_world@v.co for v in o.data.vertices],[tuple(f.vertices)for f in o.data.polygons],all_triangles=False)
  for new,b in trees:assert not b.overlap(t),(new.name,o.name,'instance')
  count+=1
 return count
def apply(s):
 assert COL not in bpy.data.collections
 limits,top,rz,az=context(s);d=bpy.context.evaluated_depsgraph_get();q=list(probes(limits))
 for name,y,x,t in q:
  p=cast(s,d,x,y);assert p and p[0]==GROUND and abs(p[1]+.02)<.0001,(name,y,x,p)
 oldnames=[ROOT,APRON,STAIR,ROAD,PARK,'花园',GROUND,'自然分枝树干','分段绿篱（非逐株定位）','淼园题石 · 浅灰黄天然石']
 oldnames += [o.name for o in s.objects if o.type=='MESH' and o.parent==s.objects[ROOT]]
 old={n:sig(s.objects[n])for n in oldnames}
 c=bpy.data.collections.new(COL);s.collection.children.link(c);c['实景']=SRC;c['旧签名']=json.dumps(old,ensure_ascii=False);c['旧裸底']=len(q)
 # Preserve even original road material user count; exact private copy
 # gives continuous road grain without changing any existing shading.
 m=s.objects[ROAD].data.materials[0].copy();m.name='教13东侧 · 原沥青同色续面'
 for name,(y0,y1)in BOUNDS.items():
  N=180 if name==EAST else 65;v=[];f=[]
  for i in range(N+1):
   y=y0+(y1-y0)*i/N;a,b=limits(name,y)
   assert all(inside(Vector((x,y,top(name,t)))) for x,t in((a,0),(b,1)))
   v.extend([(a,y,BOTTOM),(b,y,BOTTOM),(b,y,top(name,1)),(a,y,top(name,0))])
   if i:
    j=4*(i-1);f.extend([(j,j+4,j+5,j+1),(j+1,j+5,j+6,j+2),(j+2,j+6,j+7,j+3),(j+3,j+7,j+4,j)])
  f.extend([(0,1,2,3),(4*N+3,4*N+2,4*N+1,4*N)])
  me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);me.update();assert not me.validate()
  bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free()
  o=bpy.data.objects.new(name,me);c.objects.link(o);o.data.materials.append(m)
 bpy.context.view_layer.update()
 return check(s)
def check(s):
 c=bpy.data.collections[COL];assert len(c.objects)==2 and c['实景']==SRC
 for n,v in json.loads(c['旧签名']).items():assert sig(s.objects[n])==v,n
 limits,top,rz,az=context(s);d=bpy.context.evaluated_depsgraph_get()
 areas={}
 for name,(y0,y1)in BOUNDS.items():
  o=c.objects[name];assert o.type=='MESH' and not o.hide_render and not o.library
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges);vol=bm.calc_volume(signed=True);assert vol>0;bm.free()
  avg=sum(limits(name,y)[1]-limits(name,y)[0]for y in(y0,y1))/2
  areas[name]=avg*(y1-y0)
 coll=no_collision(s,d,list(c.objects));q=list(probes(limits));assert len(q)==c['旧裸底']
 for name,y,x,t in q:
  h=cast(s,d,x,y);assert h and h[0]==name and abs(h[1]-top(name,t))<.0005,(name,x,y,h)
 seams=0
 for name,(y0,y1)in BOUNDS.items():
  for j in range(40):
   y=y0+(y1-y0)*(j+.5)/40;a,b=limits(name,y)
   for x,t in((a+.035,.035/(b-a)),(b-.035,1-.035/(b-a))):
    h=cast(s,d,x,y);assert h and h[0]==name and abs(h[1]-top(name,t))<.0005,(name,x,y,h);seams+=1
   expect=(ROAD,PARK)if name==EAST else(APRON,ROAD)
   for x,n in((a-.05,expect[0]),(b+.05,expect[1])):
    h=cast(s,d,x,y);assert h and h[0]==n,(name,x,y,h,n);seams+=1
 r={'area_m2':areas,'old_support':len(q),'new_surface':len(q),'seam_rays':seams,'old_signatures':len(json.loads(c['旧签名'])),'nearby_bvh_or_instance':coll}
 print(r,flush=True);return r
