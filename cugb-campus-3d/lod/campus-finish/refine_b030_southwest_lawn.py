"""B030 west corner visible grass edges, low stone edge and actual low open wooden pickets."""
import bpy,bmesh,math,hashlib,json
from mathutils import Vector
COL="B030西南角 · 102实景草缘石边与低木栅"
P="B030西南角102 · "
FENCE=[(-105.65,248.60),(-103.43,247.78),(-98.89,243.22),(-96.38,242.54)]
STONE=[(-108.25,241.14),(-104.79,240.81),(-102.85,241.02)]
WIDTH=.35
G='OSM 校园地表'
NAMES=[P+n for n in ('浅灰连续矮石边','石边后近段草体','木栅内近段草体','尖头低木条','两条低横木')]
SRC='校方102/6664816 l 和独立100/6664818 r，同一低红瓦B030西南角；前路石球与原B030西角定位；只做实际可见近段，非测绘。'
def vec(p):return Vector((*p,0))
def unit(a,b):return (vec(b)-vec(a)).normalized()
def perp(e):return Vector((-e.y,e.x,0))
def offset_line(line,dist):
 out=[]
 for i,a in enumerate(line):
  q=vec(a);e=(vec(line[min(i+1,len(line)-1)])-vec(line[max(0,i-1)])).normalized();out.append(q+perp(e)*dist)
 return out
def ring_strip(line,lo,hi):
 return offset_line(line,lo)+list(reversed(offset_line(line,hi)))
def material(n,col):
 m=bpy.data.materials.new(n);m.diffuse_color=(*col,1);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=m.diffuse_color;p.inputs['Roughness'].default_value=.9;return m
def solid_ring(c,name,ring,bot,top,m):
 vs=[(a.x,a.y,z)for z in (bot,top)for a in ring];n=len(ring)
 fs=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n)for i in range(n)]
 return mesh(c,name,vs,fs,m)
def mesh(c,name,vs,fs,m):
 me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs);me.update();bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>.00002,(name,bm.calc_volume(signed=True));bm.to_mesh(me);bm.free();ob=bpy.data.objects.new(name,me);c.objects.link(ob);me.materials.append(m);ob['来源']=SRC;return ob
def pickets():
 for i,(a,b) in enumerate(zip(FENCE,FENCE[1:])):
  e=unit(a,b);L=(vec(b)-vec(a)).length;n=max(2,round(L/.14))
  for j in range(n):
   yield vec(a)+e*(L*(j+.5)/n),e
def prism(vs,fs,q,e,along,thick,bot,top,peak=False):
 n=perp(e);a=along/2;t=thick/2
 outline=[(-a,bot),(a,bot),(a,top-(.04 if peak else 0)),(0,top),(-a,top-.04)] if peak else [(-a,bot),(a,bot),(a,top),(-a,top)]
 k=len(outline);i=len(vs)
 for d in (-t,t):
  for u,z in outline:
   p=q+e*u+n*d;vs.append((p.x,p.y,z))
 fs.extend([tuple(i+j for j in range(k-1,-1,-1)),tuple(i+k+j for j in range(k))]+[(i+j,i+(j+1)%k,i+k+(j+1)%k,i+k+j)for j in range(k)])
def geom(c):
 stone=material(P+'浅暖灰花岗石',(.52,.51,.47));grass=material(P+'短草色',(.16,.25,.09));wood=material(P+'旧暖棕木',(.26,.17,.09))
 solid_ring(c,NAMES[0],ring_strip(STONE,-WIDTH/2,WIDTH/2),-.025,.38,stone)
 solid_ring(c,NAMES[1],ring_strip(STONE,.175,1.25),-.025,.095,grass)
 solid_ring(c,NAMES[2],ring_strip(FENCE,-.03,1.0),-.025,.074,grass)
 vs=[];fs=[]
 for q,e in pickets():prism(vs,fs,q,e,.055,.036,.064,.405,True)
 mesh(c,NAMES[3],vs,fs,wood)
 vs=[];fs=[]
 for a,b in zip(FENCE,FENCE[1:]):
  e=unit(a,b);q=(vec(a)+vec(b))*.5;L=(vec(b)-vec(a)).length
  for z in (.14,.255):prism(vs,fs,q-perp(e)*.032,e,L,.034,z,z+.045)
 mesh(c,NAMES[4],vs,fs,wood)
def sig(o):
 h=hashlib.sha256(str((o.name,tuple(tuple(r)for r in o.matrix_world),len(o.data.vertices),len(o.data.polygons),o.hide_render,o.hide_viewport)).encode())
 for v in o.data.vertices:h.update(str(tuple(v.co)).encode())
 return h.hexdigest()
def ray(s,p,z=.85):return s.ray_cast(bpy.context.view_layer.depsgraph,Vector((p.x,p.y,z)),Vector((0,0,-1)),distance=z+.17)
def row(line,offsets):
 for a,b in zip(line,line[1:]):
  e=unit(a,b);L=(vec(b)-vec(a)).length;k=max(1,math.ceil(L/.15))
  for j in range(k):
   q=vec(a)+e*(L*(j+.5)/k)
   for off in offsets:yield q+perp(e)*off
def points():
 yield from ((p,NAMES[0],.38)for p in row(STONE,[-.11,0,.1]))
 yield from ((p,NAMES[1],.095)for p in row(STONE,[.32,.66,.90]))
 yield from ((p,NAMES[2],.074)for p in row(FENCE,[.18,.47,.81]))
def guards(s):
 for p in row(STONE,[-.32,-.48]):
  h=ray(s,p);assert h[0] and h[4].name==G,(tuple(p),h[4].name if h[0]else None)
  yield h
 for p in row(FENCE,[-.2,-.4]):
  h=ray(s,p);assert h[0] and h[4].name==G,(tuple(p),h[4].name if h[0]else None)
  yield h
def apply(scene=None):
 s=scene or bpy.context.scene;assert not bpy.data.collections.get(COL);bpy.context.view_layer.update()
 # Only actual prior bare soil support; no moving roads/balls/trees or other components.
 n=0
 for p,_,_ in points():
  h=ray(s,p);assert h[0] and h[4].name==G and abs(h[1].z+.02)<.01,(tuple(p),h[4].name if h[0]else None);n+=1
 for p,e in pickets():
  h=ray(s,p);assert h[0] and h[4].name==G; n+=1
 n+=sum(1 for _ in guards(s))
 protected=[o for o in s.objects if o.type=='MESH' and (o.name.startswith(('B030','餐饮西口102','分段绿篱','自然分枝树干')) or o.name in ('residential · w627111142','residential · w544569994',G))]
 c=bpy.data.collections.new(COL);s.collection.children.link(c);c['旧面签名']=json.dumps({o.name:sig(o)for o in protected},ensure_ascii=False);c['真实旧地面']=n
 geom(c);bpy.context.view_layer.update();return check(s)
def check(scene=None):
 s=scene or bpy.context.scene;c=bpy.data.collections[COL];assert {o.name for o in c.objects}==set(NAMES)
 for n,h in json.loads(c['旧面签名']).items():assert sig(s.objects[n])==h,n
 for o in c.objects:
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0;bm.free()
 k=0
 for p,n,z in points():
  h=ray(s,p);assert h[0] and h[4].name==n and abs(h[1].z-z)<1e-4,(tuple(p),n,h[4].name if h[0]else None,h[1].z);k+=1
 k+=sum(1 for _ in guards(s))
 d=bpy.context.view_layer.depsgraph
 for q,e in pickets():
  h=ray(s,q);assert h[0] and h[4].name==NAMES[3] and abs(h[1].z-.405)<.002,(tuple(q),h[4].name if h[0]else None,h[1].z);k+=1
  # front horizontal gauge: solid picket mid-height, open gap between pickets above rails.
  n=perp(e)
  for off,expected in ((0,True),(.05,False)):
   p=q+e*off+n*.065
   ans=s.ray_cast(d,Vector((p.x,p.y,.34)),Vector((-n.x,-n.y,0)),distance=.13)
   assert bool(ans[0])==expected,(tuple(p),expected,ans[4].name if ans[0]else None)
   k+=1
 print('B030 Southwest lawn',len(c.objects),'closed meshes',k,'new and protected probes',c['真实旧地面'],'original support/clearance',len(json.loads(c['旧面签名'])),'protected signatures',flush=True);return k
