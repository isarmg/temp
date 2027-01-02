"""North west-field apron registered to the actual old oval and subsequent blue courts."""
import math,json
import bpy,bmesh
from mathutils import Vector
import refine_west_north_blue_courts as blue
COL='西运动场北侧 · 红橡胶连通面'
NAME='红胶连接 · 北侧连续面'
U0,U1=19.,blue.U1
BOT=-.035
def edges(s):
 o=s.objects[blue.TRACK];m=o.data;cnt={}
 for p in m.polygons:
  if p.normal.z>.90:
   for k in p.edge_keys:cnt[k]=cnt.get(k,0)+1
 return [(blue.local(o.matrix_world@m.vertices[a].co),blue.local(o.matrix_world@m.vertices[b].co))for (a,b),n in cnt.items()if n==1]
def fit(s):
 e=edges(s)
 x=sorted({U0,U1,*[a[0]for pair in e for a in pair if U0<a[0]<U1]})
 def upper(u):
  v=[]
  for a,b in e:
   if min(a[0],b[0])-1e-7<=u<=max(a[0],b[0])+1e-7:
    if abs(a[0]-b[0])<1e-8:v.extend([a[1],b[1]])
    else:v.append(a[1]+(b[1]-a[1])*(u-a[0])/(b[0]-a[0]))
  assert v,(u,'no actual track')
  return max(v)
 # Exact outer contour; simplify collinear control rows without changing fit.
 q=[(u,upper(u))for u in x]
 cleaned=[]
 for p in q:
  if len(cleaned)>1:
   a,b=cleaned[-2:];d=(b[0]-a[0])*(p[1]-a[1])-(b[1]-a[1])*(p[0]-a[0])
   if abs(d)<1e-7:cleaned.pop()
  cleaned.append(p)
 return cleaned
def interpolate(q,u):
 for a,b in zip(q,q[1:]):
  if a[0]-1e-7<=u<=b[0]+1e-7:return a[1]+(b[1]-a[1])*(u-a[0])/(b[0]-a[0])
 raise ValueError(u)
def protect(s):
 q={}
 for o in s.objects:
  if o.type!='MESH' or o.name==NAME:continue
  if o.name.startswith(blue.PREFIX) or o.name in (blue.GROUND,blue.TRACK,'分段绿篱（非逐株定位）','自然分枝树干') or o.name.startswith('西场 · '):q[o.name]=blue.sig(o);continue
  p=[blue.local(o.matrix_world@Vector(v))for v in o.bound_box]
  if max(v[0]for v in p)>=U0-1 and min(v[0]for v in p)<=U1+1 and max(v[1]for v in p)>=-26 and min(v[1]for v in p)<=blue.V0+1:
   q[o.name]=blue.sig(o)
 return q
def samples(q):
 # Probe densely across the continuous fill, and at both old seam edges.
 n=math.ceil((U1-U0)/.55)
 for i in range(n+1):
  u=U0+.025+(U1-U0-.05)*i/n;a=interpolate(q,u)
  rows=math.ceil((blue.V0-a)/.55)
  for j in range(rows+1):
   yield u,a+.025+(blue.V0-a-.05)*j/rows,'inside'
  yield u,a-.045,'track';yield u,blue.V0+.045,'blue'
def apply(scene=None):
 s=scene or bpy.context.scene;assert not bpy.data.collections.get(COL);blue.check(s)
 old=protect(s);q=fit(s);n=0;paint=[]
 for u,v,part in samples(q):
  h=blue.ray(s,u,v,1.75);nm=blue.nm(h)
  if part=='inside':
   if nm and nm.startswith('西场 · 环形白分道线'):
    assert v-interpolate(q,u)<.10 and h[1].z>.060,(u,v,nm,h[1].z);paint.append((u,v,nm,h[1].z))
   else:
    assert nm==blue.GROUND and abs(h[1].z+.02)<.006,(u,v,tuple(blue.world(u,v,0)),nm);n+=1
  elif part=='track':assert nm==blue.TRACK or (nm and nm.startswith('西场 · 环形白分道线')), (u,v,nm)
  else:assert nm==blue.FLOOR,(u,v,nm)
 c=bpy.data.collections.new(COL);s.collection.children.link(c);c['原实体签名']=json.dumps(old,sort_keys=True,ensure_ascii=False);c['旧地支撑']=n;c['原白线支撑']=json.dumps(paint);c['实际边界']=json.dumps(q);c['面积㎡']=sum((b[0]-a[0])*(2*blue.V0-a[1]-b[1])/2 for a,b in zip(q,q[1:]));c['依据']='2026-11-07 校方74周年原图，北侧蓝色球场与跑道连续红胶；未补图像不能独立定位的西部、东部与线标。'
 vs=[];fs=[]
 for u,v in q:vs.extend((blue.world(u,v,BOT),blue.world(u,blue.V0,BOT),blue.world(u,v,.060),blue.world(u,blue.V0,blue.TOP)))
 for i in range(len(q)-1):
  a=4*i;b=a+4;fs.extend(((a,b,b+1,a+1),(a+2,a+3,b+3,b+2),(a,a+2,b+2,b),(a+1,b+1,b+3,a+3)))
 fs.extend(((0,1,3,2),tuple(4*(len(q)-1)+k for k in(0,2,3,1))))
 o=blue.solid(c,NAME,vs,fs,s.objects[blue.TRACK].data.materials[0]);bpy.context.view_layer.update();return check(s)
def check(scene=None):
 s=scene or bpy.context.scene;c=bpy.data.collections[COL];current=protect(s);recorded=json.loads(c['原实体签名']);blue.assert_protected(s,current,recorded);assert len(c.objects)==1
 q=fit(s);assert q==[tuple(p)for p in json.loads(c['实际边界'])]
 o=s.objects[NAME];bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges);bm.free()
 assert o.data.materials[0]==s.objects[blue.TRACK].data.materials[0]
 n=0;paint={(a,b):(name,z)for a,b,name,z in json.loads(c['原白线支撑'])}
 for u,v,part in samples(q):
  h=blue.ray(s,u,v,1.75);nm=blue.nm(h)
  if part=='inside':
   if (u,v) in paint:
    assert nm==paint[u,v][0] and abs(h[1].z-paint[u,v][1])<.0001,(u,v,nm)
   else:
    assert nm==NAME,(u,v,nm)
    a=interpolate(q,u);height=.060+(blue.TOP-.060)*(v-a)/(blue.V0-a)
    assert abs(h[1].z-height)<.0015,(u,v,h[1].z,height)
  elif part=='track':assert nm==blue.TRACK or (nm and nm.startswith('西场 · 环形白分道线')),(u,v,nm)
  else:assert nm==blue.FLOOR,(u,v,nm)
  n+=1
 blue.check(s)
 print('West north red rubber apron:',round(c['面积㎡'],2),'m2;',len(q),'exact track boundary stations;',c['旧地支撑'],'prior soil supports;',n,'new/old surface probes;',len(recorded),'protected prior meshes');return n
