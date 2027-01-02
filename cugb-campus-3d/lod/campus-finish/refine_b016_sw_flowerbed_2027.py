"""B016 southwest conservative flowerbed core, preserving queue108 B018 courtyard.
Photo-registered by old southwest facade/stairs. Never alter old road or stairs."""
import bpy,bmesh,json,hashlib,struct,math,random
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from build_east_gate import noise_mat
GROUP='B016 · 图书馆 | 西南外墙实景花带内核'
P='B016西南花带 · '
BASE='OSM 校园地表'
SRC='校方004/f、004/l与独立005/l，西南墙外西侧阶北侧红花及低石缘；保守缩窄至已核B018院坪东界外至少0.10m，尺寸及植簇均为视觉估配，非实测。'
X0,X1,Y0,Y1=221.45,222.50,164.0,171.5
W=.14
BOTTOM=-.020
TOP=.075
KERB=.115

def signature(o):
 h=hashlib.sha256()
 h.update(repr((o.name,o.type,tuple(tuple(r) for r in o.matrix_world),tuple(tuple(r) for r in o.matrix_parent_inverse),o.parent.name if o.parent else None,tuple(sorted(c.name for c in o.users_collection)),o.hide_viewport,o.hide_render)).encode())
 for v in o.data.vertices:h.update(struct.pack('<3f',*v.co))
 for f in o.data.polygons:h.update(repr((tuple(f.vertices),f.material_index)).encode())
 h.update(repr(tuple(m.name if m else None for m in o.data.materials)).encode())
 return h.hexdigest()
def protected(s):
 out=[]
 for o in s.objects:
  if o.type!='MESH' or o.name.startswith(P):continue
  if o.name.startswith(('B016','秋时')) or o.name==BASE:out.append(o);continue
  pts=[o.matrix_world@Vector(q)for q in o.bound_box]
  if min(q.x for q in pts)<226 and max(q.x for q in pts)>217 and min(q.y for q in pts)<175 and max(q.y for q in pts)>160:out.append(o)
 return out
def solid(c,name,vs,fs,mat):
 me=bpy.data.meshes.new(P+name);me.from_pydata(vs,[],fs);me.update();bm=bmesh.new();bm.from_mesh(me)
 try:
  bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
  assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0
  bm.to_mesh(me)
 finally:bm.free()
 o=bpy.data.objects.new(P+name,me);c.objects.link(o);me.materials.append(mat);o['依据']=SRC;return o
def prism(c,name,poly,z0,z1,mat):
 n=len(poly);vs=[(x,y,z) for z in (z0,z1) for x,y in poly]
 fs=[tuple(reversed(range(n))),tuple(range(n,n*2))]+[(i,(i+1)%n,(i+1)%n+n,i+n)for i in range(n)]
 return solid(c,name,vs,fs,mat)
def grid():
 for i in range(10):
  for j in range(32):
   yield X0+(X1-X0)*(i+.5)/10,Y0+(Y1-Y0)*(j+.5)/32
def ray(s,x,y,z=.8):
 hit,q,n,i,o,m=s.ray_cast(bpy.context.evaluated_depsgraph_get(),Vector((x,y,z)),Vector((0,0,-1)),distance=z+.1)
 assert hit,(x,y,z);return o,q.z
def mound(c,mat,red):
 rng=random.Random(27102+red); vs=[];fs=[];rows=9
 # Plant masses are aggregate visual procedural scatter, not a field inventory.
 for j in range(rows):
  for i in range(1):
   x=X0+.56+rng.uniform(-.05,.05)
   y=Y0+.65+j*.76+rng.uniform(-.14,.14)
   if red:x+=rng.uniform(-.12,.12);y+=rng.uniform(-.15,.15)
   z=(.386+rng.uniform(-.035,.035) if red else .20+rng.uniform(-.03,.04))
   rx,ry,rz=(.09,.10,.065) if red else (.30,.36,.19)
   bm=bmesh.new()
   bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1)
   bm.verts.ensure_lookup_table();bm.verts.index_update()
   off=len(vs)
   for v in bm.verts:
    amp=1+rng.uniform(-.16,.16);vx,vy,vz=v.co
    vs.append((x+vx*rx*amp,y+vy*ry*amp,z+vz*rz*amp))
   fs.extend(tuple(off+v.index for v in f.verts)for f in bm.faces);bm.free()
 return solid(c,'花色冠层示意' if red else '低植被冠层示意',vs,fs,mat)
def apply(s):
 assert not bpy.data.collections.get(GROUP)
 assert bpy.data.collections.get('B018政楼东院 · 实景连续灰石续缘'), 'First apply unchanged B018 courtyard refinement.'
 bpy.context.window.scene=s;bpy.context.view_layer.update()
 n=0
 for x,y in grid():
  o,z=ray(s,x,y);assert o.name==BASE and abs(z-BOTTOM)<.001,(x,y,o.name,z);n+=1
 old={o.name:signature(o)for o in protected(s)}
 c=bpy.data.collections.new(GROUP);s.collection.children.link(c);c['依据']=SRC;c['保护旧网格']=json.dumps(old,ensure_ascii=False);c['原裸地探针']=n
 ground=noise_mat(P+'花带草土','506b28','739141',.96,7.4,102,.002)
 edge=noise_mat(P+'浅暖灰石缘','a6a49a','c0beb3',.92,5.2,123,.001)
 low=noise_mat(P+'深绿色灌丛示意','31521c','57722d',.96,9.8,123,.004)
 floral=noise_mat(P+'红花色块','9b2538','c94748',.88,6.2,123,.002)
 prism(c,'连续草土',[(X0+W,Y0),(X1,Y0),(X1,Y1-W),(X0+W,Y1-W)],BOTTOM,TOP,ground)
 prism(c,'可见低石缘',[(X0,Y0),(X0+W,Y0),(X0+W,Y1-W),(X1,Y1-W),(X1,Y1),(X0,Y1)],BOTTOM,KERB,edge)
 mound(c,low,False);mound(c,floral,True)
 bpy.context.view_layer.update()
 return check(s)
def bvh(o):
 return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(f.vertices)for f in o.data.polygons])
def check(s):
 c=s.collection.children[GROUP];assert len(c.objects)==4
 old=json.loads(c['保护旧网格']);assert all(signature(s.objects[n])==v for n,v in old.items())
 apron=s.objects['政楼东院 · 原灰石院坪向东续面']
 assert abs(max((apron.matrix_world@v.co).x for v in apron.data.vertices)-221.35)<.0005
 assert all(min((o.matrix_world@v.co).x for v in o.data.vertices)>=221.44999 for o in c.objects)
 assert all(not bvh(o).overlap(bvh(apron)) for o in c.objects)
 bpy.context.window.scene=s;bpy.context.view_layer.update()
 garden=s.objects[P+'连续草土']
 # Preserve the actual candidate check; cache BVHs rather than rebuild per probe.
 trees={o.name:bvh(o) for o in c.objects}
 for x,y in grid():
  name=P+('可见低石缘' if x<X0+W or y>Y1-W else '连续草土')
  target=s.objects[name]
  q,_,_,_=trees[name].ray_cast(Vector((x,y,.65)),Vector((0,0,-1)),.8)
  assert q and abs(q.z-(KERB if target!=garden else TOP))<.0003,(x,y,name,q)
 n=0
 for x,y in grid():
  o,z=ray(s,x,y);assert o.name.startswith(P),(x,y,o.name,z);n+=1
 for y in (Y0-.08,Y1+.08):
  for x in (X0+.3,X0+1.1,X1-.1):
   o,z=ray(s,x,y);assert not o.name.startswith(P)
 for x in (X0-.08,X1+.08):
  for y in (Y0+.3,(Y0+Y1)/2,Y1-.3):
   o,z=ray(s,x,y);assert not o.name.startswith(P)
 for o in c.objects:
  bm=bmesh.new();bm.from_mesh(o.data)
  try:assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0
  finally:bm.free()
 return {'editable_closed_meshes':len(c.objects),'protected_old_native_meshes':len(old),'original_ground_probes':c['原裸地探针'],'actual_surface_probes':n,'actual_component_surface_probes':n,'outside_controls':12,'nominal_grass_soil_m2':round((X1-X0-W)*(Y1-Y0-W),3),'nominal_kerb_m':round(Y1-Y0+X1-X0-W,3)}
