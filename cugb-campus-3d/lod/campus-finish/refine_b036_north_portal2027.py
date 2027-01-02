"""B036 photo-registered narrower portal, east low windows and lateral ramp."""
import contextlib,hashlib,json,struct
import bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_dining_b036 import Facade,deps,window
COL="B036 · 北入口2027双站重配准"
P="B036北入口实景 · "
MARK="B036北入口100/101"
A=(-51.343,221.964); B=(-100.601,221.474)
EAST,WEST=7.65,14.85; CENTER=(EAST+WEST)/2
R0,R1,R2=3.30,7.35,8.15; D0,D1=.43,1.63
STEP_E,STEP_W=R2,15.23; TOP=.56
SOURCE="校方全景100/l/f/r、101/r/b、099/b，双站长檐消失点和角点估配；坡、低窗及门为实见；均非测绘。"
MIXED=("北门 · 红砖凸出侧柱","北门凸柱 · 暖红板材横细缝","北门凸柱 · 暖红板材竖细缝","北门 · 竖向灰铝百叶叠条")
STAIR=("北门 · 连续的深化基座","北门 · 四级石板踏步","北门 · 每级灰石踏沿")
PORTAL_PREFIX=("北门 · ","北门上部 · ","北门顶上 · ","高位浅色石板与门斗交接","北门凸柱 · ","地大餐饮中心 · 独立活字")
def face():return Facade(A,B)
def local(e,p):
 q=p-e.a;return q.dot(e.v),q.dot(e.n),q.z
def original_group(s):
 g=next(c for c in s.collection.children_recursive if c.name.startswith("北门 · 四阶、多联玻璃门"))
 return [o for o in g.objects if o.name.startswith(PORTAL_PREFIX)]
def raw(o):
 h=hashlib.sha256()
 h.update(repr((o.type,tuple(tuple(r)for r in o.matrix_basis),tuple(tuple(r)for r in o.matrix_parent_inverse),o.parent.name if o.parent else None,tuple(sorted(c.name for c in o.users_collection)))).encode())
 if o.type=='MESH':
  for v in o.data.vertices:h.update(struct.pack('<3f',*v.co))
  for p in o.data.polygons:h.update(repr((tuple(p.vertices),p.material_index)).encode())
  h.update(repr(tuple(m.name for m in o.data.materials)).encode())
 else:h.update(repr((o.data.body,o.data.font.name,o.data.size,o.data.extrude,o.data.bevel_depth)).encode())
 return h.hexdigest()
def mat_from(old,name):
 return next(o for o in old if o.type=='MESH' and o.name.startswith(name)).data.materials[0]
def solid(c,label,verts,faces,material):
 m=bpy.data.meshes.new(P+label);m.from_pydata(verts,[],faces);m.update();m.materials.append(material)
 o=bpy.data.objects.new(P+label,m);c.objects.link(o)
 bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(m);bm.free()
 return o
def prism(c,e,label,u0,u1,d0,d1,z0,z1,mat):
 vs=[e.point(u,d,-.022)for u,d in ((u0,d0),(u1,d0),(u1,d1),(u0,d1))]
 vs += [e.point(u,d,z)for u,d,z in ((u0,d0,z0),(u1,d0,z1),(u1,d1,z1),(u0,d1,z0))]
 return solid(c,label,vs,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat)
def toe_link(scene,c,e,mat):
 road=scene.objects['residential · w1478721513'];
 tree=BVHTree.FromPolygons([road.matrix_world@v.co for v in road.data.vertices],[tuple(f.vertices)for f in road.data.polygons])
 def edge(d):
  lo,hi=.90,1.20
  down=Vector((0,0,-1));p=lambda u:tree.ray_cast(e.point(u,d,.2),down,.3)[0]
  assert p(lo) is not None and p(hi) is None
  for _ in range(15):
   mid=(lo+hi)/2
   if p(mid) is not None:lo=mid
   else:hi=mid
  return hi+.002,p(lo).z
 a,az=edge(.44);b,bz=edge(1.625)
 assert 1.0<a<1.06 and 1.0<b<1.06 and .045<az<.06 and .045<bz<.06
 corners=((a,.44,az),(2.55,.44,-.0139),(2.55,1.625,-.0139),(b,1.625,bz))
 vs=[e.point(u,d,-.022)for u,d,z in corners]+[e.point(u,d,z)for u,d,z in corners]
 return solid(c,'坡脚接原东道短石坡',vs,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat)
def remap(e,p):
 u,d,z=local(e,p);return e.point(CENTER+(u-10)*(WEST-EAST)/11.72,d,z)
def copy_mesh(c,e,o,west_only=False):
 ob=o.copy();ob.data=o.data.copy();ob.name=P+o.name;ob.data.name=ob.name
 matrix=o.matrix_world.copy();ob.parent=None;ob.matrix_world=matrix;c.objects.link(ob)
 if west_only:
  points=[local(e,matrix@v.co)[0] for v in ob.data.vertices]
  assert all(all(points[i]>10 for i in f.vertices) or all(points[i]<10 for i in f.vertices) for f in ob.data.polygons)
  bm=bmesh.new();bm.from_mesh(ob.data);bmesh.ops.delete(bm,geom=[v for v in bm.verts if local(e,matrix@v.co)[0]<10],context='VERTS')
  bm.to_mesh(ob.data);bm.free()
  if o.name.startswith(MIXED[:3]):
   a,b=16.065,18.415
   for v in ob.data.vertices:
    u,d,z=local(e,matrix@v.co)
    if a-.15<=u<=b+.15:v.co=matrix.inverted()@e.point(WEST+(u-a)*(b-WEST)/(b-a),d,z)
 else:
  inv=matrix.inverted()
  for v in ob.data.vertices:v.co=inv@remap(e,matrix@v.co)
 ob.data.update();return ob
def apply(scene):
 assert scene.collection.children.get(COL) is None
 e=face();old=original_group(scene);assert len(old)==38,len(old)
 assert all(not o.hide_render and not o.hide_viewport for o in old)
 c=bpy.data.collections.new(COL);scene.collection.children.link(c)
 c['依据']=SOURCE;c['旧名与签名']=json.dumps({o.name:raw(o)for o in old},ensure_ascii=False);c['历史可逆']=True
 for o in old:
  if o.name.startswith(STAIR):continue
  if o.type=='MESH':copy_mesh(c,e,o,west_only=o.name.startswith(MIXED))
  else:
   assert o.type=='FONT';ob=o.copy();ob.data=o.data.copy();ob.name=P+o.name;matrix=o.matrix_world.copy();ob.parent=None;matrix.translation=remap(e,matrix.translation);ob.matrix_world=matrix;c.objects.link(ob)
 _,Batches,_=deps();m={}
 for k,name in (('stone',STAIR[0]),('sill',STAIR[2]),('brick','北门上部 · 暖红瓷板背墙'),('cement','高位浅色石板与门斗交接'),('steel','北门 · 黑灰直竖主框'),('black','北门 · 深框凹廊'),('glass','北门 · 多联玻璃活动扇'),('louver','北门 · 竖向灰铝百叶叠条')):
  m[k]=mat_from(old,name)
 b=Batches(c)
 for j in range(4):
  depth=1.63-.32*j;z=.14*(j+1)
  e.box(b,P+'四级石板踏步',m['stone'],(STEP_E+STEP_W)/2,depth/2,z/2,STEP_W-STEP_E,depth,z)
  e.box(b,P+'每级灰石踏沿',m['sill'],(STEP_E+STEP_W)/2,depth,z-.029,STEP_W-STEP_E,.08,.058)
 windows=((1.30,2.20),(2.98,4.00),(4.63,5.72),(6.40,7.34))
 zrows=((.80,2.50),(4.50,6.35))
 for u0,u1 in ((.18,.88),(.88,windows[0][0]),*((a[1],d[0]) for a,d in zip(windows,windows[1:])),(windows[-1][1],EAST)):
  if u1>u0:e.box(b,P+'东段暖红砖实墙',m['brick'],(u0+u1)/2,.09,4.09,u1-u0,.17,8.18)
 for i,(u0,u1)in enumerate(windows):
  u=(u0+u1)/2;w=u1-u0
  for z0,z1 in ((0,zrows[0][0]),(zrows[0][1],zrows[1][0]),(zrows[1][1],8.18)):
   e.box(b,P+'东段暖红砖实墙',m['brick'],u,.09,(z0+z1)/2,w,.17,z1-z0)
  for j,(z0,z1)in enumerate(zrows):window(e,b,m,u,(z0+z1)/2,w-.06,z1-z0-.05,P+f'东段低墙窗{j+1}',1,d=.18)
 for u,w in ((2.56,.63),(4.31,.57),(6.10,.64)):
  e.box(b,P+'东段浅石竖肋',m['cement'],u,.23,4.09,w,.38,8.18)
 e.box(b,P+'东段连续檐口',m['louver'],(EAST+.04)/2,.26,8.27,EAST-.04,.50,.18)
 for i in range(49):e.box(b,P+'东北角灰百叶',m['louver'],.39,.27,.10+i*.164,.66,.28,.054)
 prism(c,e,'东侧连续实坡',R0,R1,D0,D1,.006,TOP,m['stone'])
 prism(c,e,'坡顶联通平台',R1,R2,D0,D1,TOP,TOP,m['stone'])
 prism(c,e,'坡顶门扇间短联通段',EAST,R2,0.0,D0,TOP,TOP,m['stone'])
 # Preserve the old forecourt; only infill the former broad stairs'
 # uncovered footprint and ramp toe with a flush, independent stone patch.
 prism(c,e,'北入口台脚石坪',2.55,16.22,.44,1.625,-.0139,-.0139,m['stone'])
 toe_link(scene,c,e,m['stone'])
 def z(u):return .006+(TOP-.006)*(u-R0)/(R1-R0)
 for i in range(6):
  u=R0+(R1-R0)*i/5
  b.tube(P+'坡栏六竖支',m['louver'],e.point(u,D1-.055,z(u)),e.point(u,D1-.055,z(u)+.88),.024,.024,10)
 for h in (.60,.88):b.tube(P+'坡栏两横杆',m['louver'],e.point(R0,D1-.055,z(R0)+h),e.point(R1,D1-.055,z(R1)+h),.025,.025,12)
 b.flush()
 for o in c.objects:o[MARK]=True;o['依据']=SOURCE
 for o in old:o.hide_render=True;o.hide_viewport=True
 bpy.context.view_layer.update()
 return check(scene)
@contextlib.contextmanager
def history(scene):
 c=scene.collection.children.get(COL)
 if c is None:
  yield;return
 old=json.loads(c['旧名与签名'])
 assert all(scene.objects[n].hide_render and scene.objects[n].hide_viewport and raw(scene.objects[n])==sig for n,sig in old.items())
 assert all(o.get(MARK) and not o.hide_render and not o.hide_viewport for o in c.objects)
 try:
  for n in old:scene.objects[n].hide_render=False;scene.objects[n].hide_viewport=False
  for o in c.objects:o.hide_render=True;o.hide_viewport=True
  bpy.context.view_layer.update();yield
 finally:
  for n in old:scene.objects[n].hide_render=True;scene.objects[n].hide_viewport=True
  for o in c.objects:o.hide_render=False;o.hide_viewport=False
  bpy.context.view_layer.update()
def check(s):
 c=s.collection.children.get(COL);assert c and c['依据']==SOURCE
 old=json.loads(c['旧名与签名']);assert set(old)=={o.name for o in original_group(s)}
 assert all(s.objects[n].hide_render and s.objects[n].hide_viewport and raw(s.objects[n])==sig for n,sig in old.items()),[(n,s.objects[n].hide_render,s.objects[n].hide_viewport,raw(s.objects[n])==sig)for n,sig in old.items() if not(s.objects[n].hide_render and s.objects[n].hide_viewport and raw(s.objects[n])==sig)]
 assert all(o.get(MARK) and not o.hide_render and not o.hide_viewport for o in c.objects)
 assert len([o for o in c.objects if o.type=='FONT'])==6
 assert len([o for o in c.objects if o.name.startswith(P+'东段低墙窗') and '青灰玻璃' in o.name])==2
 e=face();dg=bpy.context.evaluated_depsgraph_get();count=0
 def cast(u,d,z,direction,length):
  ok,p,n,_,o,_=s.ray_cast(dg,e.point(u,d,z),direction,distance=length)
  assert ok,(u,d,z)
  return p,o
 for j in range(32):
  u=R0+(R1-R0)*(j+.5)/32
  for d in (.55,1.0,1.4):
   p,o=cast(u,d,1.1,Vector((0,0,-1)),1.2)
   expected=.006+(TOP-.006)*(u-R0)/(R1-R0)
   assert o.name==P+'东侧连续实坡' and abs(p.z-expected)<.001,(p,o.name,expected)
   count+=1
 for u in (7.5,7.85,8.05):
  for d in (.55,1.0,1.4):
   p,o=cast(u,d,1.1,Vector((0,0,-1)),.8)
   assert o.name==P+'坡顶联通平台' and abs(p.z-TOP)<.001
   count+=1
 for u in (9,11,13,14.8):
  for j in range(4):
   depth=1.63-.32*j
   p,o=cast(u,depth-.16,1.1,Vector((0,0,-1)),1.2)
   assert o.name.startswith(P+'四级石板踏步') and abs(p.z-.14*(j+1))<.001,(p,o.name,j)
   count+=1
 for u in (1.75,3.49,5.18,6.87):
  for z in (1.55,5.30):
   p,o=cast(u,1.8,z,-e.n,2.)
   assert '东段低墙窗' in o.name,(u,z,o.name)
   count+=1
 for u,d in ((2.65,.6),(3.05,1.),(15.8,1.4),(7.9,.2)):
  p,o=cast(u,d,.59 if u==7.9 else 1.1,Vector((0,0,-1)),1.25)
  if u==7.9:assert o.name==P+'坡顶门扇间短联通段' and abs(p.z-TOP)<.001
  else:assert o.name==P+'北入口台脚石坪' and abs(p.z+.0139)<.001,(u,d,p,o.name)
  count+=1
 for u in (1.2,1.5,2.,2.45):
  for d in (.55,1.0,1.4):
   p,o=cast(u,d,.30,Vector((0,0,-1)),.4)
   assert o.name==P+'坡脚接原东道短石坡' and -.014<p.z<.051,(p,o.name)
   count+=1
 for u in (9,11,14.):
  for d in (1.74,2.3):
   p,o=cast(u,d,.35,Vector((0,0,-1)),.4)
   assert o.name.startswith('北门接道 · ') and -.03<p.z<.06,(p,o.name)
   count+=1
 for n in (P+'东侧连续实坡',P+'坡顶联通平台',P+'坡顶门扇间短联通段',P+'北入口台脚石坪',P+'坡脚接原东道短石坡'):
  o=s.objects[n];bm=bmesh.new();bm.from_mesh(o.data)
  try:assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>.001
  finally:bm.free()
 eye=Vector((-66.8,241.4,2.25));glyphs=0
 for o in c.objects:
  if o.type!='FONT':continue
  ev=o.evaluated_get(dg);mesh=ev.to_mesh()
  try:front=max((q for q in mesh.polygons if q.normal.z>.99),key=lambda q:q.area);point=o.matrix_world@front.center
  finally:ev.to_mesh_clear()
  ray=point-eye;ok,q,n,_,found,_=s.ray_cast(dg,eye,ray.normalized(),distance=ray.length+.005)
  assert ok and found==o,(o.name,found.name if found else None)
  glyphs+=1
 assert glyphs==6
 # Independent actual BVH clearance vs all visible prior east/SE/roof and northwest corner meshes.
 target_prefixes=('B036玻璃核心 · ','B036东南复位 · ','北墙西段 · ','B036 · 灰蓝双片屋面','B036西北角 · ','餐饮西口102 · ')
 protected=[o for o in s.objects if o.type=='MESH' and not o.hide_render and o.name.startswith(target_prefixes)]
 pairs=0
 def bvh(o):return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(f.vertices)for f in o.data.polygons])
 cached=[(q,bvh(q)) for q in protected]
 for o in c.objects:
  if o.type!='MESH':continue
  tree=bvh(o)
  for q,other in cached:
   assert not tree.overlap(other),(o.name,q.name)
   pairs+=1
 return {'protected_mesh_bvh_pairs':pairs,'old_native_objects_preserved':len(old),'new_editable_objects':len(c.objects),'real_ramp_window_step_probes':count,'north_entry_width_m_model':WEST-EAST,'east_lateral_ramp_m_model':R1-R0,'new_font_glyphs':6}

def legacy_check(fn,scene,*args,**kwargs):
 """Replay an unchanged old assertion on the exact old native state only."""
 with history(scene):return fn(scene,*args,**kwargs)
