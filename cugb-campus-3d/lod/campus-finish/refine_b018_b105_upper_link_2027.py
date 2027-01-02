"""B018/B105: evidence-backed upper connection envelope only.
Do not close the original east-west path or infer actual internal construction.
Coordinates use original archived footprint overlap, not field survey."""
import bpy,bmesh,math,json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
GROUP='B018/B105 · 两楼间实证上部连接外壳'
TAG='B018-B105 upper connection 2027'
NAMES=('B018-B105连接 · 名义屋面','B018-B105连接 · 名义底板','B018-B105连接 · 西侧简化围护','B018-B105连接 · 东侧简化围护')
ROOTS={'B018':'w299166714','B105':'w1213749876'}
SOURCE='校方2023全景003/b+l+u，独立058/f，2025/2026 Wayback同位连续屋面；只补旧底图间上部外壳，不猜内部、窗轴或底层墙；原地面贯通保留。'
X0,X1=184.10,204.26;Z0,Z1=4.75,22.74;GAP=.055;WIDTH=.15;SLAB=.16
# Registered original roots: B018 north (183.929,196.361)..(204.731,196.952),
# B105 south (182.721,203.885)..(204.474,203.725). Same corners are independently checked.
def south(x):return 196.361+(x-183.929)*(.591/20.802)+GAP
def north(x):return 203.885-(x-182.721)*(.160/21.753)-GAP
def strip(a,b):return ((a,south(a)),(b,south(b)),(b,north(b)),(a,north(a)))
POLY=strip(X0,X1)
def area(p):return .5*sum(a[0]*b[1]-b[0]*a[1]for a,b in zip(p,p[1:]+p[:1]))
def material(key,col):
 n='B018-B105连接 · '+key;m=bpy.data.materials.get(n)
 if m:return m
 m=bpy.data.materials.new(n);m.diffuse_color=(*col,1);m.use_nodes=True;q=m.node_tree.nodes.get('Principled BSDF');q.inputs['Base Color'].default_value=(*col,1);q.inputs['Roughness'].default_value=.84
 return m
def box(c,name,p,zs,ze,mat):
 n=len(p);v=[(x,y,z)for z in(zs,ze)for x,y in p];f=[tuple(range(n-1,-1,-1)),tuple(range(n,n*2))]+[(i,(i+1)%n,(i+1)%n+n,i+n)for i in range(n)]
 me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);me.update();me.materials.append(mat)
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
 o=bpy.data.objects.new(name,me);c.objects.link(o);o[TAG]=True;o['依据']=SOURCE;o['尺度']='名义外壳，不是测绘或结构施工图';return o
def cast(s,d,a,b):
 v=Vector(b)-Vector(a);h,p,n,_,o,_=s.ray_cast(d,Vector(a),v.normalized(),distance=v.length)
 return (o.name,p)if h else (None,p)
def roots(s):
 out={}
 for code,key in ROOTS.items():
  a=[o for o in s.objects if o.get('档案编号')==code]
  assert len(a)==1 and a[0].get('地图ID')==key;out[code]=a[0]
 for code,expected in [('B018',[(183.929,196.361),(204.731,196.952)]),('B105',[(182.721,203.885),(204.474,203.725)])]:
  v=[out[code].matrix_world@q.co for q in out[code].data.vertices]
  for x,y in expected:assert any(abs(p.x-x)<.001 and abs(p.y-y)<.001 for p in v)
 return out
def grid():
 for i in range(81):
  x=X0+(X1-X0)*(i+.5)/81
  for j in range(28):
   y=south(x)+(north(x)-south(x))*(j+.5)/28
   yield x,y
def ground(s,d):
 r=[]
 for x,y in grid():
  n,p=cast(s,d,(x,y,4.65),(x,y,-.4))
  assert n is not None and not n.startswith('B018-B105连接'),(x,y,n,p)
  r.append((n,round(p.z,5)))
 return r
def old_passage(s,d):
 # Exact historical B105 two directions and adjacent solid wall; additionally
 # original B018/B105 intervening E-W route at three lateral sections/levels.
 a,b=(205.1,207.02,1.65),(181.63,207.14,1.65)
 assert cast(s,d,a,b)[0]is None and cast(s,d,b,a)[0]is None
 n,p=cast(s,d,(205.1,209.98,1.65),(181.63,210.17,1.65))
 assert n and s.objects[n].get('立面归属')=='B105'
 n=3
 for y in (200.3,201.0,201.7):
  for z in (.18,1.65,3.2,4.45):
   a,b=(183.6,y,z),(205.0,y,z)
   h,_=cast(s,d,a,b);assert h is None,(y,z,h)
   h,_=cast(s,d,b,a);assert h is None,(y,z,h);n+=2
 return n
def apply(s):
 assert not s.collection.children.get(GROUP);roots(s);d=bpy.context.evaluated_depsgraph_get()
 old_passage(s,d);g=ground(s,d);k=0
 # Prove the entire candidate was originally open upward; no new roof above
 # prior roof, tree, or facade surface may be substituted unnoticed.
 for (x,y),(n,z)in zip(grid(),g):
  o,q=cast(s,d,(x,y,30),(x,y,-.3))
  assert o==n and abs(q.z-z)<.0001,(x,y,o,n,q.z,z);k+=1
 c=bpy.data.collections.new(GROUP);s.collection.children.link(c)
 c['原地面']=json.dumps(g,ensure_ascii=False,separators=(',',':'));c['原露天空隙探针']=k;c['依据']=SOURCE
 c['备注']='保守重叠宽度、约55毫米拟合接缝、整体留空底层。只四件独立外壳，不造实体实心楼或内部隔层。'
 roof=material('屋面灰',(.32,.34,.32));face=material('浅灰实景外皮估配',(.67,.68,.65));under=material('底面浅灰',(.58,.59,.56))
 box(c,NAMES[0],POLY,Z1-SLAB,Z1,roof)
 box(c,NAMES[1],POLY,Z0,Z0+SLAB,under)
 box(c,NAMES[2],strip(X0,X0+WIDTH),Z0+SLAB,Z1-SLAB,face)
 box(c,NAMES[3],strip(X1-WIDTH,X1),Z0+SLAB,Z1-SLAB,face)
 bpy.context.view_layer.update();return check(s)
def bounds(o,M=None):
 q=[(M or o.matrix_world)@Vector(x)for x in o.bound_box]
 return [(min(p[k]for p in q),max(p[k]for p in q))for k in range(3)]
def near(a,b):return all(t[0]<=u[1]+.0001 and u[0]<=t[1]+.0001 for t,u in zip(a,b))
def tree(o,M=None):return BVHTree.FromPolygons([(M or o.matrix_world)@v.co for v in o.data.vertices],[tuple(f.vertices)for f in o.data.polygons])
def check(s):
 roots(s);c=s.collection.children[GROUP];assert len(c.objects)==4;d=bpy.context.evaluated_depsgraph_get()
 assert [list(z)for z in ground(s,d)]==json.loads(c['原地面'])
 passages=old_passage(s,d);k=0
 for x,y in grid():
  n,p=cast(s,d,(x,y,30),(x,y,-.3));assert n==NAMES[0] and abs(p.z-Z1)<.0001,(x,y,n,p)
  n,p=cast(s,d,(x,y,Z0-.02),(x,y,Z0+.12));assert n==NAMES[1]and abs(p.z-Z0)<.0001,(x,y,n,p);k+=1
 assert k==c['原露天空隙探针']
 walls=0;cavity=0
 for i in range(18):
  z=Z0+SLAB+.2+(Z1-Z0-2*SLAB-.4)*(i+.5)/18
  for y in(198.,199.5,201.,202.5):
   for x,targ,delta in ((X0,NAMES[2],.4),(X1,NAMES[3],-.4)):
    n,p=cast(s,d,(x-delta,y,z),(x+delta,y,z));assert n==targ and abs(p.x-x)<.0002,(x,y,z,n,p);walls+=1
   # Verify cavity is not solid and no invented floor: from central interior
   # between slabs the entire short vertical path and cross-y path remain empty.
   n,p=cast(s,d,(194,y,Z0+SLAB+.05),(194,y,Z1-SLAB-.05));assert n is None,(y,n,p);cavity+=1
 for x in (185.,188.,194.,200.,204.):
  for z in(5.1,8.0,12.,16.,20.,22.5):
   n,p=cast(s,d,(x,200.,z),(x,south(x)-.3,z));assert n and n.startswith('政楼 ·'),(x,z,n,p)
   assert .015<south(x)-p.y<.10
   n,p=cast(s,d,(x,200.,z),(x,north(x)+.3,z));assert n and n.startswith('B105 ·'),(x,z,n,p)
   assert .015<p.y-north(x)<.10;cavity+=2
 oldtested=0;instances=0
 for name in NAMES:
  o=c.objects[name];assert o.get(TAG) and o.visible_get() and not o.hide_render
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold and e.is_contiguous for e in bm.edges) and bm.calc_volume(signed=True)>0;bm.free()
  bb=bounds(o);a=tree(o)
  for old in s.objects:
   if old.get(TAG) or old.type!='MESH' or old.hide_render or old.hide_viewport or not near(bb,bounds(old)):continue
   assert not a.overlap(tree(old.evaluated_get(d))),(o.name,old.name);oldtested+=1
  for inst in d.object_instances:
   old=inst.object
   if not inst.is_instance or old.type!='MESH' or not near(bb,bounds(old,inst.matrix_world)):continue
   assert not a.overlap(tree(old,inst.matrix_world)),(o.name,old.name);instances+=1
 return {'editable_closed_shell_parts':4,'nominal_roof_m2':round(area(POLY),3),'nominal_height_m':Z1,'clear_ground_nominal_m':Z0,'actual_original_open_sky_rays':k,'roof_top_rays':k,'soffit_rays':k,'protected_ground_rays':k,'historical_and_clear_passage_rays':passages,'side_rays':walls,'empty_cavity_and_preserved_endwall_rays':cavity,'old_bvh_tested':oldtested,'nearby_instances':instances}
