"""B011 north entrance existing platform extension to actual old roadway; no old geometry edits."""
import bpy,bmesh,math,hashlib,json,struct
from mathutils import Vector
COL='教13北主门 · 实景连续浅石前庭'
P='教13北门前庭 · '
NAMES=(P+'连续石坪',P+'临原路浅石外缘')
ROAD='residential · w437731462'
GROUND='OSM 校园地表'
CURB='北侧临道路缘'
APRON='北侧门前短灰石平台'
U0,U1=4.0,32.5
WIDTH=.155;INNER_TOP=.2485;OUTER_TOP=.1835;BOTTOM=-.027
A=Vector((300.436,258.028,0));E=Vector((35.785,.492,0)).normalized();N=Vector((-E.y,E.x,0))
SRC='校方072/6664846 f 与独立073/6664845 r可辨北主门大阶、浅灰石坪与旧沥青路相接；仅真实连续开口，不新增临时蓝线、隔离绳、车辆。'
def uv(p):
 v=p-A;return v.dot(E),v.dot(N)
def world(u,d,z=0):
 p=A+E*u+N*d;p.z=z;return p
def coords(o):return [uv(o.matrix_world@v.co)for v in o.data.vertices]
def road_segs(s):
 o=s.objects[ROAD];v=coords(o);counts={}
 for p in o.data.polygons:
  for e in p.edge_keys:
   k=tuple(sorted(e));counts[k]=counts.get(k,0)+1
 return [(v[i],v[j])for (i,j),cnt in counts.items()if cnt==1]
def frontier(segments,u):
 d=[]
 for (u0,d0),(u1,d1)in segments:
  if abs(u1-u0)<1e-7:continue
  if min(u0,u1)-1e-7<=u<=max(u0,u1)+1e-7:
   x=d0+(d1-d0)*(u-u0)/(u1-u0)
   if x>6:d.append(x)
 assert d,(u,'actual road edge missing')
 return min(d)
def rows(s):
 inner=max(v[1]for v in coords(s.objects[CURB]))
 assert abs(inner-4.705)<.004,inner
 seg=road_segs(s);xs=[U0+(U1-U0)*i/114 for i in range(115)]
 xs+= [u for ab in seg for u,d in ab if U0<u<U1 and 7<d<17]
 xs=sorted(set(round(x,6)for x in xs))
 rows=[(u,inner,frontier(seg,u)) for u in xs]
 assert all(11<a<13.5 for _,_,a in rows),(min(r[2]for r in rows),max(r[2]for r in rows))
 return rows
def height(d,inner,outer):return INNER_TOP+(OUTER_TOP-INNER_TOP)*(d-inner)/(outer-WIDTH-inner)
def sig(o):
 h=hashlib.sha256()
 for r in o.matrix_world:h.update(struct.pack('4d',*r))
 for v in o.data.vertices:h.update(struct.pack('3d',*v.co))
 for f in o.data.polygons:h.update(str(tuple(f.vertices)).encode())
 h.update(str((len(o.data.vertices),len(o.data.polygons),o.hide_render,o.hide_viewport)).encode());return h.hexdigest()
def protect(s):
 names=(ROAD,GROUND,CURB,APRON,'北大堂入口 · 踏沿','北大堂入口 · 台阶','北侧图示蓝色细地面标线','residential · w437731465','自然分枝树干','分段绿篱（非逐株定位）')
 return {n:sig(s.objects[n])for n in names if n in s.objects and s.objects[n].type=='MESH'}
def ray(s,u,d,z=.7):
 p=world(u,d,z);return s.ray_cast(bpy.context.view_layer.depsgraph,p,Vector((0,0,-1)),distance=z+.10)
def samples(r):
 for (u0,i0,o0),(u1,i1,o1)in zip(r,r[1:]):
  u=(u0+u1)/2;inner=(i0+i1)/2;outer=(o0+o1)/2
  yield u,inner,outer
def material(curb=False):
 m=bpy.data.materials.new(P+('浅灰石外缘材质'if curb else '浅灰地面大板程序材质'));m.diffuse_color=(.47,.48,.45,1)if curb else(.53,.54,.51,1);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=m.diffuse_color;p.inputs['Roughness'].default_value=.9
 if not curb:
  t=m.node_tree;n=t.nodes;l=t.links;g=n.new('ShaderNodeNewGeometry')
  vec=n.new('ShaderNodeVectorRotate');vec.rotation_type='Z_AXIS';vec.inputs['Angle'].default_value=-math.atan2(E.y,E.x);l.new(g.outputs['Position'],vec.inputs['Vector'])
  b=n.new('ShaderNodeTexBrick');b.offset=.5;b.offset_frequency=2;b.inputs['Scale'].default_value=1;b.inputs['Brick Width'].default_value=.62;b.inputs['Row Height'].default_value=.60;b.inputs['Mortar Size'].default_value=.003;b.inputs['Mortar Smooth'].default_value=.001
  b.inputs['Color1'].default_value=(.50,.51,.49,1);b.inputs['Color2'].default_value=(.58,.59,.56,1);b.inputs['Mortar'].default_value=(.34,.35,.33,1);l.new(vec.outputs['Vector'],b.inputs['Vector']);l.new(b.outputs['Color'],p.inputs['Base Color'])
  q=n.new('ShaderNodeBump');q.invert=True;q.inputs['Strength'].default_value=.17;q.inputs['Distance'].default_value=.0012;l.new(b.outputs['Fac'],q.inputs['Height']);l.new(q.outputs['Normal'],p.inputs['Normal'])
 return m
def mesh(c,name,r,curb):
 vs=[];fs=[]
 for u,i,o in r:
  if curb:a,b,z0,z1=o-WIDTH,o,OUTER_TOP,OUTER_TOP
  else:a,b,z0,z1=i,o-WIDTH,INNER_TOP,OUTER_TOP
  vs.extend([world(u,a,BOTTOM),world(u,b,BOTTOM),world(u,b,z1),world(u,a,z0)])
 for j in range(len(r)-1):
  for k in range(4):fs.append((j*4+k,j*4+(k+1)%4,(j+1)*4+(k+1)%4,(j+1)*4+k))
 fs.extend([(3,2,1,0),tuple((len(r)-1)*4+k for k in range(4))])
 m=bpy.data.meshes.new(name);m.from_pydata(vs,[],fs);m.update();bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));assert all(e.is_manifold for e in bm.edges)and bm.calc_volume(signed=True)>0;bm.to_mesh(m);bm.free();m.update();m.materials.append(material(curb));o=bpy.data.objects.new(name,m);c.objects.link(o);o['依据']=SRC;return o
def apply(scene=None):
 s=scene or bpy.context.scene;assert bpy.data.collections.get(COL) is None;bpy.context.view_layer.update();r=rows(s);k=0
 for u,i,o in samples(r):
  # Old apron edge; old bare gap; already built actual asphalt past new boundary.
  for p in (i+.012,i+.14,i+(o-i)*.25,i+(o-i)*.5,i+(o-i)*.75,o-WIDTH-.04,o-WIDTH*.5,o-.026):
   h=ray(s,u,p);assert h[0]and h[4].name==GROUND and abs(h[1].z+.02)<.005,(u,p,h[4].name if h[0]else None);k+=1
  h=ray(s,u,i-.035);assert h[0]and h[4].name==CURB;k+=1
  h=ray(s,u,o+.025);assert h[0]and h[4].name==ROAD;k+=1
 c=bpy.data.collections.new(COL);s.collection.children.link(c);c['旧网格签名']=json.dumps(protect(s),ensure_ascii=False);c['原支承边缘探针']=k
 c['照片与模型估配']=SRC;c['面积']=sum((b[0]-a[0])*((a[2]-a[1])+(b[2]-b[1]))/2 for a,b in zip(r,r[1:]));c['边缘米范围']=[min(x[2]for x in r),max(x[2]for x in r)]
 mesh(c,NAMES[0],r,False);mesh(c,NAMES[1],r,True);bpy.context.view_layer.update();return check(s)
def check(scene=None):
 s=scene or bpy.context.scene;c=bpy.data.collections[COL];assert {o.name for o in c.objects}==set(NAMES);r=rows(s);assert protect(s)==json.loads(c['旧网格签名'])
 for o in c.objects:
  b=bmesh.new();b.from_mesh(o.data);assert all(e.is_manifold for e in b.edges) and b.calc_volume(signed=True)>0;b.free()
 k=0
 for u,i,o in samples(r):
  for p,n,z in [(p,NAMES[0],height(p,i,o))for p in (i+.012,i+.14,i+(o-i)*.25,i+(o-i)*.5,i+(o-i)*.75,o-WIDTH-.04)]+[(p,NAMES[1],OUTER_TOP)for p in (o-WIDTH*.5,o-.026)]:
   h=ray(s,u,p);assert h[0]and h[4].name==n and abs(h[1].z-z)<.0002,(u,p,n,h[4].name if h[0]else None,h[1].z,z);k+=1
  h=ray(s,u,i-.035);assert h[0]and h[4].name==CURB and abs(h[1].z-.2535)<.002;k+=1
  h=ray(s,u,o+.025);assert h[0]and h[4].name==ROAD and abs(h[1].z-.052)<.002;k+=1
 print('Teach13 north forecourt',round(c['面积'],2),'m2',k,'new and old seam probes',c['原支承边缘探针'],'old support probes',len(json.loads(c['旧网格签名'])),'old signatures, 2 closed meshes',flush=True);return k
