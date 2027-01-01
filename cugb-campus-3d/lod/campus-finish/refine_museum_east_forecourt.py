"""B065 east forecourt: registered stone apron, four grass bands, two light posts."""
import bpy,bmesh,hashlib,math
from mathutils import Vector
COL='校史馆东院 · 实景前坪'
FLOOR='校史馆东院 · 连续灰石沿墙前坪'
GREEN='校史馆东院 · 四段草面'
CURB='校史馆东院 · 四段浅灰石缘'
POST='校史馆东院 · 两座深灰方形灯柱'
PANEL='校史馆东院 · 灯柱乳白竖面'
GROUND='OSM 校园地表'
ROAD='service · w1478721524'
ROOT='B065 · 中国地质大学校史馆 · w980542746'
UPPER='史馆 · 素面体块补高（不推断背立面）'
S1='史馆 · 东口1 · 石质门槛'
S4='史馆 · 东口4 · 石质门槛'
OLD=(ROOT,UPPER,S1,S4,'史馆 · 东竖窗3 · 可编辑玻璃','史馆 · 东面底层连续窗下 · 可编辑玻璃',GROUND,ROAD,'自然分枝树干','B018 · 综合办公楼 · w299166714')
SOURCE='校方2023年057/l、057/b与独立058/r照片；东立面双雨篷、五窗轴、真实沿墙草缘与方柱灯；估配非测绘。'
U0=.015;U1=.985;V0=.145;V1=1.40
RANGES=((.025,.143),(.214,.428),(.472,.675),(.765,.975))
LIGHTS=(.29,.79)
def frame(s):
 o=s.objects[ROOT]
 vs=[o.matrix_world@v.co for v in o.data.vertices]
 bottom=[v for v in vs if v.z<.10];assert len(bottom)==4
 a,b=sorted(sorted(bottom,key=lambda v:v.x)[-2:],key=lambda v:v.y)
 a.z=b.z=0;t=(b-a).normalized();n=t.cross(Vector((0,0,1)));L=(b-a).length
 assert 36.6<L<36.65 and n.x>.99
 return a,t,n,L
def pt(f,u,v,z):
 a,t,n,L=f;q=a+t*(u*L)+n*v;q.z=z;return q
def edge(s,f,u):
 a,t,n,L=f;o=s.objects[ROAD]
 vs=[o.matrix_world@v.co-a for v in o.data.vertices];pq=[(v.dot(t)/L,v.dot(n))for v in vs];ns=[]
 for p in o.data.polygons:
  q=[pq[i]for i in p.vertices]
  for v,w in zip(q,q[1:]+q[:1]):
   if min(v[0],w[0])<=u<max(v[0],w[0]):ns.append(v[1]+(w[1]-v[1])*(u-v[0])/(w[0]-v[0]))
 assert ns,(u,ns);return min(ns)
def rows(s,f):
 a,t,n,L=f;o=s.objects[ROAD]
 return sorted(set([U0,U1]+[U0+(U1-U0)*i/100 for i in range(1,100)]+[float((o.matrix_world@v.co-a).dot(t)/L)for v in o.data.vertices if U0<(o.matrix_world@v.co-a).dot(t)/L<U1]))
def sig(o):
 h=hashlib.sha256()
 for v in o.matrix_world:h.update(repr(tuple(v)).encode())
 for v in o.data.vertices:h.update(repr(tuple(v.co)).encode())
 for p in o.data.polygons:h.update(repr(tuple(p.vertices)).encode())
 return h.hexdigest()
def mat(name,color,tile=False):
 m=bpy.data.materials.get(name) or bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True
 n=m.node_tree.nodes;p=n.get('Principled BSDF');p.inputs['Base Color'].default_value=(*color,1);p.inputs['Roughness'].default_value=.87
 if tile:
  tc=n.new('ShaderNodeTexCoord');br=n.new('ShaderNodeTexBrick');br.inputs['Scale'].default_value=1; br.inputs['Brick Width'].default_value=.48;br.inputs['Row Height'].default_value=.24;br.inputs['Mortar Size'].default_value=.0025
  br.inputs['Color1'].default_value=(.54,.53,.49,1);br.inputs['Color2'].default_value=(.49,.48,.45,1);br.inputs['Mortar'].default_value=(.40,.39,.37,1)
  m.node_tree.links.new(tc.outputs['Object'],br.inputs['Vector']);m.node_tree.links.new(br.outputs['Color'],p.inputs['Base Color'])
 return m
def mesh(col,name,vs,fs,m):
 me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs);me.update();assert not me.validate()
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0;bm.to_mesh(me);bm.free()
 o=bpy.data.objects.new(name,me);col.objects.link(o);me.materials.append(m);o['来源']=SOURCE;return o
def box(vs,fs,f,u0,u1,v0,v1,z0,z1):
 a=len(vs);vs.extend(pt(f,u,v,z)for z in (z0,z1)for u,v in ((u0,v0),(u1,v0),(u1,v1),(u0,v1)))
 fs.extend(tuple(a+i for i in t)for t in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)))
def ring(vs,fs,f,u0,u1,v0,v1,h,z0,z1):
 L=f[-1];du=h/L;a=len(vs)
 outer=((u0,v0),(u1,v0),(u1,v1),(u0,v1));inner=((u0+du,v0+h),(u1-du,v0+h),(u1-du,v1-h),(u0+du,v1-h))
 vs.extend(pt(f,u,v,z)for z in (z0,z1)for rect in (outer,inner)for u,v in rect)
 for i in range(4):
  j=(i+1)%4;fs.extend(tuple(a+k for k in p)for p in ((i,j,4+j,4+i),(8+i,12+i,12+j,8+j),(i,8+i,8+j,j),(4+i,4+j,12+j,12+i)))
def floor(s,col,f):
 vs=[];fs=[];rr=rows(s,f)
 for u in rr:
  e=edge(s,f,u);assert 1.55<e<2.9,(u,e)
  vs.extend(pt(f,u,v,z)for v,z in ((V0,-.025),(e,-.025),(e,.049),(V0,.049)))
 for i in range(len(rr)-1):
  a=4*i;b=a+4
  for j in range(4):k=(j+1)%4;fs.append((a+j,b+j,b+k,a+k))
 fs.extend(((0,1,2,3),tuple(range(len(vs)-1,len(vs)-5,-1))))
 return mesh(col,FLOOR,vs,fs,mat(FLOOR+'材',(.52,.51,.47),True))
def build(s,col,f):
 floor(s,col,f);v=[];p=[];w=[];q=[]
 for a,b in RANGES:
  ring(v,p,f,a,b,V0,V1,.075,.048,.104)
  box(w,q,f,a+.075/f[-1],b-.075/f[-1],V0+.075,V1-.075,.048,.086)
 mesh(col,CURB,v,p,mat(CURB+'材',(.63,.62,.58)))
 mesh(col,GREEN,w,q,mat(GREEN+'材',(.29,.43,.12)))
 v=[];p=[];w=[];q=[]
 for u in LIGHTS:
  # Pole stands in the courtyard, outside the grass strip and on the old
  # bare interval, without crossing the old service route.
  h=.075/f[-1];vc=1.64
  box(v,p,f,u-h,u+h,vc-.075,vc+.075,.048,2.10)
  box(w,q,f,u-.047/f[-1],u+.047/f[-1],vc+.075,vc+.079,.72,1.93)
 mesh(col,POST,v,p,mat(POST+'材',(.24,.25,.25)))
 mesh(col,PANEL,w,q,mat(PANEL+'材',(.78,.79,.75)))
def cast(s,f,u,v,z=1.7,dist=1.75):
 p=pt(f,u,v,z);h,q,_,_,o,_=s.ray_cast(bpy.context.evaluated_depsgraph_get(),p,Vector((0,0,-1)),distance=dist)
 assert h,(u,v,z);return o.name,q.z
def probes(s,f,post):
 n=0
 for i in range(1,140):
  u=U0+(U1-U0)*i/140;e=edge(s,f,u)
  for v in (.24,.65,1.15,1.45,(1.45+e)/2,e-.035):
   name,z=cast(s,f,u,v);old_thresh=name in (S1,S4)
   lawn=any(a+.075/f[-1]<u<b-.075/f[-1] for a,b in RANGES) and V0+.075<v<V1-.075
   border=any(a<u<b for a,b in RANGES) and V0<v<V1 and not lawn
   pillar=any(abs(u-c)*f[-1]<.075 and 1.565<v<1.715 for c in LIGHTS)
   if old_thresh:assert v<.46 and .18<z<.19
   elif post:
    expected=POST if pillar else GREEN if lawn else CURB if border else FLOOR
    assert name==expected,(u,v,name,expected,z)
   else:assert name==GROUND and abs(z+.02)<.002,(u,v,name,z)
   n+=1
  name,z=cast(s,f,u,e+.06);assert name==ROAD and abs(z-.049)<.003,(u,name,z);n+=1
 # Verify the two door widths and both outside lane crosscuts physically.
 for u,a,b in ((.178,.156,.2),(.72,.689,.751)):
  for q in (a+.008,u,b-.008):
   for v in (.55,.80,1.10,1.37):
    name,z=cast(s,f,q,v);assert name==(FLOOR if post else GROUND),(q,v,name);n+=1
 for u in LIGHTS:
  assert edge(s,f,u)>1.78
  for v in (1.58,1.64,1.70):
   name,z=cast(s,f,u,v,2.30,2.35);assert name==(POST if post else GROUND),(u,v,name,z);n+=1
 return n
def apply(s):
 bpy.context.window.scene=s;assert COL not in bpy.data.collections;f=frame(s);c=bpy.data.collections.new(COL);s.collection.children.link(c)
 for n in OLD:c['old_'+n]=sig(s.objects[n])
 c['old_probes']=probes(s,f,False);build(s,c,f);bpy.context.view_layer.update()
 c['依据']=SOURCE;return check(s)
def check(s):
 c=bpy.data.collections[COL];f=frame(s)
 assert {o.name for o in c.objects}=={FLOOR,GREEN,CURB,POST,PANEL}
 for n in OLD:assert sig(s.objects[n])==c['old_'+n],n
 for o in c.objects:
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0;bm.free()
 n=probes(s,f,True);rr=rows(s,f);L=f[-1]
 # Actual diffuser and body remain separate editable solids.
 for u in LIGHTS:
  for z,expected in ((.5,POST),(1.0,PANEL),(1.6,PANEL),(2.0,POST)):
   hit,p,_,_,o,_=s.ray_cast(bpy.context.evaluated_depsgraph_get(),pt(f,u,1.85,z),-f[2],distance=.35)
   assert hit and o.name==expected,(u,z,o.name if hit else None,expected)
   n+=1
 area=sum((edge(s,f,a)+edge(s,f,b)-2*V0)*(b-a)*L/2 for a,b in zip(rr,rr[1:]))
 return {'editable_meshes':5,'curbed_grass_bands':4,'permanent_lights':2,'apron_m2':round(area,2),'grass_m2':round(sum((b-a)*L*(V1-V0)for a,b in RANGES),2),'old_probes':c['old_probes'],'new_probes':n,'preserved_old_signatures':len(OLD)}
