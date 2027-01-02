"""2026 confirmed east apron between original teaching lane and terminal partition."""
import bpy,bmesh,hashlib,json,struct
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_scope_correction import inside
from refine_dorm9_se_lower2025 import satellite_overlay
from refine_teaching_lane import PAVERS,EDGES
COL='教2教3夹道 · 东端实景灰石续面'
NAME='教2教3夹道 · 原灰石东端连续铺接'
TAG='2026东端实景续面'
GROUND='OSM 校园地表';WALK='教2东 · 窄灰铺砖步道'
APRON='教3北院 · 灰色错缝砖接地带 2'
PILLAR='夹道端 · 淡石柱';PANEL='夹道端 · 实体冷灰板'
X0,X1=451.406,461.27;BOT=-.027
S=((X0,178.27),(454.0,178.30),(459.65,179.05),(X1,179.05));N=181.98
SRC='2026-09-08校方道路维修原照314527，2023独立全景015/b与016/f：灰石铺面连续至端墙前，保留既有教2东步道、教3北草坪和端墙。'
def sig(o):
 h=hashlib.sha256()
 for v in o.data.vertices:h.update(struct.pack('<3f',*v.co))
 for f in o.data.polygons:h.update(struct.pack('<II',len(f.vertices),f.material_index));h.update(struct.pack('<'+'I'*len(f.vertices),*f.vertices))
 return [o.parent.name if o.parent else '',[round(x,6)for r in o.matrix_world for x in r],h.hexdigest(),[m.name for m in o.data.materials],o.hide_viewport,o.hide_render]
def low(x):
 for (a,b),(c,d) in zip(S,S[1:]):
  if x<=c+1e-6:return b+(d-b)*(x-a)/(c-a)
 raise ValueError(x)
def top(x):
 if x<X0+.06:return -.0191
 if x<X0+.46:return -.0191+.0061*(x-X0-.06)/.40
 if x>X1-.46:return -.013-.0061*(x-X1+.46)/.46
 return -.013
def cast(s,d,x,y,z=.45):
 h,p,_,_,o,_=s.ray_cast(d,Vector((x,y,z)),Vector((0,0,-1)),distance=.60)
 return (o.name,p.z)if h else None
def bounds(o):return [o.matrix_world@v.co for v in o.data.vertices]
def context(s):
 roots=[o for o in s.objects if o.get('档案编号') in ('B008','B009')];assert len(roots)==2 and {o.get('地图ID')for o in roots}=={'w171762555','w171762556'}
 p,e,w,a,k,q=[s.objects[n]for n in(PAVERS,EDGES,WALK,APRON,PILLAR,PANEL)]
 assert w.parent in roots and not p.parent and not e.parent and not a.parent and not k.parent
 assert len(p.data.vertices)==16 and len(e.data.vertices)==32
 assert abs(max(v.x for v in bounds(p))-451.4)<.0002 and abs(max(v.x for v in bounds(e))-451.4)<.0002
 assert abs(max(v.y for v in bounds(a))-178.999)<.003 and min(v.y for v in bounds(w))>183.82
 assert min(v.x for v in bounds(k))>461.414 and min(v.x for v in bounds(q))>461.55
 return roots
def probes():
 for j in range(160):
  x=X0+(X1-X0)*(j+.5)/160;a=low(x)
  for k in range(12):yield x,a+(N-a)*(k+.5)/12
def bv(o,d=None):
 o=o.evaluated_get(d)if d else o
 return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(f.vertices)for f in o.data.polygons],all_triangles=False)if o.data.polygons else None
def overlap(s,d,new):
 tree=bv(new);count=0
 def near(p):return not(min(q.x for q in p)>X1 or max(q.x for q in p)<X0 or min(q.y for q in p)>N or max(q.y for q in p)<S[0][1] or min(q.z for q in p)>-.013 or max(q.z for q in p)<BOT)
 for old in s.objects:
  if old.type!='MESH' or old==new or old.name==GROUND or old.hide_viewport or old.hide_render or old.hide_get():continue
  if old.name=='S2B_50TMK_20260923_0_L2A':assert satellite_overlay(old);continue
  if not near([old.matrix_world@Vector(q)for q in old.bound_box]):continue
  t=bv(old,d)
  if t:assert not tree.overlap(t),(NAME,old.name);count+=1
 for i in d.object_instances:
  if not i.is_instance or i.object.type!='MESH':continue
  o=i.object
  if not near([i.matrix_world@Vector(q)for q in o.bound_box])or not o.data.polygons:continue
  t=BVHTree.FromPolygons([i.matrix_world@v.co for v in o.data.vertices],[tuple(f.vertices)for f in o.data.polygons],all_triangles=False)
  assert not tree.overlap(t),(NAME,o.name,'instance');count+=1
 return count
def apply(s):
 assert COL not in bpy.data.collections
 roots=context(s);d=bpy.context.evaluated_depsgraph_get();q=list(probes())
 for x,y in q:
  p=cast(s,d,x,y);assert p and p[0]==GROUND and abs(p[1]+.02)<.00015,(x,y,p)
 names={PAVERS,EDGES,WALK,APRON,PILLAR,PANEL,GROUND,'自然分枝树干','分段绿篱（非逐株定位）'}
 names|={o.name for o in s.objects if o.type=='MESH' and (o in roots or o.parent in roots or o.name.startswith(('教3北院 · ','夹道端 · ')))}
 old={n:sig(s.objects[n])for n in names}
 c=bpy.data.collections.new(COL);s.collection.children.link(c);c['实景']=SRC;c['旧签名']=json.dumps(old,ensure_ascii=False);c['旧裸底']=len(q)
 v=[];f=[];xs=sorted(set([x for x,_ in S]+[X0+.06,X0+.46,X1-.46]+[X0+(X1-X0)*i/100 for i in range(101)]))
 for i,x in enumerate(xs):
  a=low(x);z=top(x);assert N-a>2.9
  assert all(inside(Vector((x,y,z)))for y in (a,N))
  v.extend([(x,a,BOT),(x,N,BOT),(x,N,z),(x,a,z)])
  if i:
   j=4*(i-1);f.extend([(j,j+4,j+5,j+1),(j+1,j+5,j+6,j+2),(j+2,j+6,j+7,j+3),(j+3,j+7,j+4,j)])
 n=len(xs)-1;f.extend([(0,1,2,3),(4*n+3,4*n+2,4*n+1,4*n)])
 me=bpy.data.meshes.new(NAME);me.from_pydata(v,[],f);me.update();assert not me.validate()
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free()
 o=bpy.data.objects.new(NAME,me);c.objects.link(o);o[TAG]=True;o['实景']=SRC
 m=s.objects[PAVERS].data.materials[0].copy();m.name='夹道2026 · 原浅灰石板东端同色续面';o.data.materials.append(m)
 c['新网格签名']=json.dumps(sig(o),ensure_ascii=False)
 bpy.context.view_layer.update();return check(s)
def exact(s):
 c=bpy.data.collections[COL];o=c.objects[NAME]
 assert len(c.objects)==1 and not list(c.children) and c['实景']==SRC and o[TAG] and o['实景']==SRC and not o.hide_viewport and not o.hide_render and not o.hide_get()
 assert o.type=='MESH' and not o.library and not o.parent and sig(o)==json.loads(c['新网格签名'])
 return c,o
def verify_historical_join(s):
 c,o=exact(s);d=bpy.context.evaluated_depsgraph_get();n=0
 # Original old check probes at xmax + .03, for all original five inboard y positions.
 for f in (.05,.29,.50,.73,.95):
  y=178.346+(181.904-178.346)*f
  h=cast(s,d,451.43,y);assert h and h[0]==NAME and abs(h[1]+.0191)<.00015,(y,h);n+=1
 return o,n
def check(s):
 c,o=exact(s);context(s)
 for n,v in json.loads(c['旧签名']).items():assert sig(s.objects[n])==v,n
 d=bpy.context.evaluated_depsgraph_get();bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges)and bm.calc_volume(signed=True)>0;bm.free()
 count=overlap(s,d,o);q=list(probes());assert len(q)==c['旧裸底']
 for x,y in q:
  h=cast(s,d,x,y);assert h and h[0]==NAME and abs(h[1]-top(x))<.0003,(x,y,h)
 seam=0
 for j in range(26):
  f=(j+.5)/26;y=178.37+(181.88-178.37)*f
  for x,n,z in ((451.37,PAVERS,-.018609),(451.43,NAME,-.0191)):
   h=cast(s,d,x,y);assert h and h[0]==n and abs(h[1]-z)<.0003,(x,y,h);seam+=1
 for j in range(36):
  x=X0+(X1-X0)*(j+.5)/36
  for y in (low(x)+.035,N-.035):
   h=cast(s,d,x,y);assert h and h[0]==NAME and abs(h[1]-top(x))<.0003,(x,y,h);seam+=1
  h=cast(s,d,x,N+.075);assert h and h[0]==GROUND and abs(h[1]+.02)<.0002,(x,h);seam+=1
 for x,y in ((461.18,182.71),(461.32,180.5),(461.32,181.5)):
  h=cast(s,d,x,y);assert h and h[0]==GROUND and abs(h[1]+.02)<.0002,(x,y,h);seam+=1
 _,legacy=verify_historical_join(s)
 area=sum((c-a)*(N-(b+d)/2)for (a,b),(c,d)in zip(S,S[1:]))
 r={'area_m2':area,'old_support':len(q),'new_surface':len(q),'seam_rays':seam,'old_signatures':len(json.loads(c['旧签名'])),'nearby_bvh_or_instance':count,'legacy_join':legacy}
 print(r,flush=True);return r
