"""Separate B029 southeast grass bed and apron, matched to real old south wing and east walk."""
import bpy,bmesh,hashlib
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
import refine_teach4_east_walk as old
COL='教4东南角 · 实景翼墙草坪与灰坪'
GRASS='教4东南角 · 翼墙草坪'
CURB='教4东南角 · 连续浅石缘'
PAVE='教4东南角 · L形连续灰坪'
BASE='B029 · 教4楼 · w381398540';GROUND='OSM 校园地表'
A=Vector((353.001,147.455,0));V=(Vector((365.698,147.728,0))-A).normalized();N=V.cross(Vector((0,0,1)))
U0,U1=.38,12.35;D0,D1,D2=.52,3.72,4.92;CW=.12
ANCHORS=(GROUND,BASE,old.OLD,old.JOINT,old.PAVE,old.SUP,'路旁间断草带','自然分枝树干','分段绿篱（非逐株定位）','教4临路东端 · 炭灰石基','教4临路东端 · 红砖主体面','摇篮路东段 · 东段连续沥青双向轴')
def xyz(u,d,z):return A+V*u+N*d+Vector((0,0,z))
def uv(q):q=q-A;return q.dot(V),q.dot(N)
def sig(o):
 return hashlib.sha256(repr(([tuple(v.co)for v in o.data.vertices],[(tuple(p.vertices),p.material_index)for p in o.data.polygons],tuple(m.name for m in o.data.materials),tuple(tuple(r)for r in o.matrix_world),o.hide_render,o.hide_viewport)).encode()).hexdigest()
def triangulate(p):
 vs=[Vector((u,d,0))for u,d in p];return [tuple((q if isinstance(q,int) else vs.index(q))for q in t)for t in tessellate_polygon([vs])]
def plans(s):
 a,b,d0,d1,lo,hi=old.bounds(s)
 q0=uv(old.xyz(a,d0,0));q1=uv(old.xyz(a,d1,0))
 assert 12.95<q0[0]<13.1 and 15.1<q1[0]<15.3 and abs(q0[1])<.01 and abs(q1[1])<.01,(q0,q1)
 # One physical connected apron: exact shared south edge of the existing east apron.
 p=[(U0,D1),(U1,D1),(U1,D0),(12.74,D0),q0,q1,(q1[0],D0),(q1[0],D1),(q1[0],D2),(U0,D2)]
 f=[(3,4,5),(3,5,6),(2,3,7),(3,6,7),(2,7,1),(0,1,9),(1,7,8),(1,8,9)]
 z=[.096]*len(p);z[4]=z[5]=hi
 cur=[(U0,D0),(U0+CW,D0),(U0+CW,D1-CW),(U1-CW,D1-CW),(U1-CW,D0),(U1,D0),(U1,D1),(U0,D1)]
 g=[(U0+CW,D0),(U1-CW,D0),(U1-CW,D1-CW),(U0+CW,D1-CW)]
 return ((GRASS,g,triangulate(g),[.068]*4),(CURB,cur,triangulate(cur),[.112]*8),(PAVE,p,f,z))
def ray(s,dg,u,d):
 h,p,_,_,o,_=s.ray_cast(dg,xyz(u,d,.75),Vector((0,0,-1)),distance=.95);assert h,(u,d);return o.name,p.z
def sample(pl):
 name,p,tri,z=pl
 for t in tri:
  a,b,c=t
  # Barycentric probes never land on an edge, but check the actual physical top triangles.
  for i in range(1,14):
   for j in range(1,15-i):
    x=i/15;y=j/15;w=1-x-y;u=p[a][0]*x+p[b][0]*y+p[c][0]*w;d=p[a][1]*x+p[b][1]*y+p[c][1]*w
    yield u,d,z[a]*x+z[b]*y+z[c]*w
def mesh(c,pl,mat):
 name,p,tr,z=pl;n=len(p);verts=[tuple(xyz(u,d,-.021))for u,d in p]+[tuple(xyz(u,d,h))for (u,d),h in zip(p,z)]
 fs=[tuple(reversed(t))for t in tr]+[tuple(n+i for i in t)for t in tr]+[(i,(i+1)%n,(i+1)%n+n,i+n)for i in range(n)]
 me=bpy.data.meshes.new(name);me.from_pydata(verts,[],fs);me.update();assert not me.validate();me.materials.append(mat)
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));assert all(e.is_manifold for e in bm.edges)and bm.calc_volume(signed=True)>0;bm.to_mesh(me);bm.free()
 o=bpy.data.objects.new(name,me);c.objects.link(o);o['依据']='2022竣工209132与2023独立040/r；真实东短坪数据及可见南翼草地灰坪边界的保守估配，非测绘。';return o
def apply(s):
 assert not bpy.data.collections.get(COL);prior={n:sig(s.objects[n])for n in ANCHORS};dg=bpy.context.evaluated_depsgraph_get();pl=plans(s);counts={}
 for q in pl:
  count=0
  for u,d,z in sample(q):
   name,h=ray(s,dg,u,d);assert name==GROUND and abs(h+.02)<.001,(q[0],u,d,name,h);count+=1
  counts[q[0]]=count
 c=bpy.data.collections.new(COL);s.collection.children.link(c)
 grass=s.objects['路旁间断草带'].data.materials[0];pave=s.objects[old.PAVE].data.materials[0];stone=s.objects[old.PAVE].data.materials[1]
 for q,m in zip(pl,(grass,stone,pave)):mesh(c,q,m)
 for n,sha in prior.items():c['原签名:'+n]=sha
 for n,k in counts.items():c['原裸底:'+n]=k
 bpy.context.view_layer.update();return check(s)
def check(s):
 c=bpy.data.collections[COL];assert set(o.name for o in c.objects)=={GRASS,CURB,PAVE}
 for n in ANCHORS:assert c['原签名:'+n]==sig(s.objects[n]),n
 pl=plans(s);dg=bpy.context.evaluated_depsgraph_get();cnt={};vol={};area={}
 for q in pl:
  name,p,t,z=q;o=c.objects[name];bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges)and bm.calc_volume(signed=True)>0;vol[name]=round(bm.calc_volume(signed=True),5);bm.free()
  area[name]=round(abs(sum(p[i][0]*p[(i+1)%len(p)][1]-p[(i+1)%len(p)][0]*p[i][1]for i in range(len(p))))/2,3)
  count=0
  for u,d,h in sample(q):
   n,v=ray(s,dg,u,d);assert n==name and abs(v-h)<.00015,(name,u,d,n,v,h);count+=1
  cnt[name]=count
 # Actual common old apron edge, its original surface is still unmodified.
 a,b,d0,d1,lo,hi=old.bounds(s);seam=0
 for i in range(21):
  d=d0+(d1-d0)*(i+.5)/21
  for u,name in ((a-.015,PAVE),(a+.015,old.OLD)):
   q=old.xyz(u,d,.75);hit,p,_,_,o,_=s.ray_cast(dg,q,Vector((0,0,-1)),distance=.95);assert hit and o.name==name and abs(p.z-hi)<.004,(u,d,o.name if hit else None,p.z if hit else None);seam+=1
 # Grass and visible curb to the grey apron, plus negative probes outside reconstructed region.
 joints=0
 for i in range(32):
  u=U0+CW+.05+(U1-U0-2*CW-.1)*(i+.5)/32
  for d,n in ((D1-CW-.035,GRASS),(D1-CW+.035,CURB),(D1+.035,PAVE)):
   name,h=ray(s,dg,u,d);assert name==n,(u,d,name,n);joints+=1
 for u in (U0+.2,3,6,9,U1-.2,14.5):
  n,z=ray(s,dg,u,D2+.06);assert n==GROUND and abs(z+.02)<.001,(u,n,z)
 return {'closed_meshes':3,'areas_m2':area,'volumes_m3':vol,'old_signatures':len(ANCHORS),'before_ground':sum(c['原裸底:'+q[0]]for q in pl),'new_surface_points':sum(cnt.values()),'old_apron_seam_points':seam,'grass_curb_apron_points':joints,'outside_controls':6}
