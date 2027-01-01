"""B014 northeast visible curved apron, two evidenced tree pits and grey connecting paving."""
import bpy,bmesh,math
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
from mathutils.bvhtree import BVHTree
from refine_dorm9_se_lower2025 import satellite_overlay
GROUP='学14东北096 · 转角前坪与两树穴'
TAG='学14东北096转角前坪'
PANO='https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/'
SOURCE=' ; '.join(PANO+str(i)+'/imgs/mobile_'+d+'.jpg'for i,d in((63820815,'l'),(63820816,'r'),(63820817,'b')))
ROOT='B014 · 学14楼 · w244249225';GROUND='OSM 校园地表';SAT='S2B_50TMK_20260923_0_L2A'
OLDWEST='学14北面 · 灰石前庭';OLDPATH='096转角 · 灰板短接道基层';OLDPLAZA='B022东南广场 · 连续石铺面'
OLDSTONE='学14南路114 · 贴边浅石缘';OLDWARM='学14南路114 · 连续窄砖步带'
NAMES=tuple('学14东北角096 · '+k for k in('暖砖前坪含两树穴','连续圆顺浅灰石缘','广场灰石连接面','两穴深土','两树浅白下干','两树可辨上干与主枝','两株低复杂度绿冠'))
Z=Vector((0,0,1));BASE=-.0205;XWEST=24.404
RAW=((35.37,224.58),(35.40,228.81),(35.187,230.816),(34.749,231.718),(34.301,232.213),(33.295,232.311),(31.957,232.213),(30.168,231.898),(28.186,231.834),(25.543,231.626),(XWEST,231.55))
TREES=((30.92,231.06,.35,.125,8.9,1.48),(26.36,231.08,.31,.115,8.0,1.40))
def tree(o,dg=None):
 e=o.evaluated_get(dg)if dg else o
 return BVHTree.FromPolygons([e.matrix_world@v.co for v in e.data.vertices],[tuple(p.vertices)for p in e.data.polygons],all_triangles=False)
def north_y(x):return 226.507+(227.424-226.507)*(x-.710)/(31.291-.710)+.27
def east_x(y):return 31.291+(33.088-31.291)*(227.424-y)/(227.424-168.005)+.23
def ramp(x,z):return .063+(z-.063)*min(1,max(0,(x-XWEST)/.65))
def smooth(q):
 q=[Vector(p)for p in q]
 for _ in range(2):
  q=[q[0],*[u for a,b in zip(q,q[1:])for u in(a*.75+b*.25,a*.25+b*.75)],q[-1]]
 return q
def edge_curve():
 p=smooth(RAW)
 out=[]
 for j,v in enumerate(p):
  a=p[max(0,j-1)];b=p[min(len(p)-1,j+1)];u=(b-a).normalized()
  out.append((v,Vector((-u.y,u.x))))
 return out
def off(q,delta):
 return [(max(XWEST,(p+n*delta).x),(p+n*delta).y)for p,n in q]
def path_edge(scene,y):
 o=scene.objects[OLDPATH];vs=[o.matrix_world@q.co for q in o.data.vertices];xs=[]
 for e in o.data.edges:
  a,b=[vs[i]for i in e.vertices]
  if min(a.y,b.y)<=y<=max(a.y,b.y) and abs(a.y-b.y)>1e-7:
   x=a.x+(b.x-a.x)*(y-a.y)/(b.y-a.y)
   if 35<x<37:xs.append(x)
 assert xs and 35.5<min(xs)<36.1,(y,xs)
 return min(xs)-.004
def outlines(scene):
 q=edge_curve();outer=off(q,0);inner=off(q,.13);ap=off(q,.133);outside=off(q,-.003)
 # Turf holes reflect only the two root positions actually seen in 096/l.
 holes=[[(x-r,y-r),(x+r,y-r),(x+r,y+r),(x-r,y+r)]for x,y,r,*_ in TREES]
 p=ap+[(XWEST,north_y(XWEST)),(31.52,227.70),(east_x(ap[0][1]),ap[0][1])]
 c=outer+inner[::-1]
 # Independent observed surrounding grey paving meets actual prior B022 and
 # 096 edges without erasing their original slabs or surface geometry.
 outside[0]=(outside[0][0],RAW[0][1]);outside[-1]=(XWEST,outside[-1][1])
 y0=outside[0][1]
 g=outside+[(XWEST,235.496),(24.604,235.496),(24.604,235.504),(25.404,237.796),(35.296,237.796),(35.696,235.496),(35.856,231.496),(35.896,230.50)]
 ysteps=[230.47,229.9,228.81,227.7,226.68,225.6,y0]
 g.extend((path_edge(scene,y),y)for y in ysteps)
 return p,c,g,holes
def inside(p,poly):
 x,y=p;res=False
 for a,b in zip(poly,poly[1:]+poly[:1]):
  if (a[1]>y)!=(b[1]>y) and x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]:res=not res
 return res
def area(poly):return abs(sum(a[0]*b[1]-b[0]*a[1]for a,b in zip(poly,poly[1:]+poly[:1]))/2)
class Mesh:
 def __init__(self):self.v=[];self.f=[]
 def add(self,v,f):
  k=len(self.v);self.v.extend(Vector(q)for q in v);self.f.extend(tuple(k+i for i in q)for q in f)
 def solid(self,poly,holes,zfun,base,ramp_split=False):
  # Constrained 2D triangulation of exact rim and real holes. Select interior
  # triangles, close every outer/inner boundary with walls; no fragmented tiles.
  split=[]
  if ramp_split:
   xp=XWEST+.65;pp=[]
   for a,b in zip(poly,poly[1:]+poly[:1]):
    pp.append(a)
    if min(a[0],b[0])<xp<max(a[0],b[0]):
     t=(xp-a[0])/(b[0]-a[0]);q=(xp,a[1]+t*(b[1]-a[1]));split.append(len(pp));pp.append(q)
   assert len(split)==2,split
   poly=pp
  loops=[poly,*holes];v=[];e=[]
  for loop in loops:
   i=len(v);v.extend(Vector(p)for p in loop);e.extend((i+j,i+(j+1)%len(loop))for j in range(len(loop)))
  if split:e.append(tuple(split))
  vv,ee,ff,*_=delaunay_2d_cdt(v,e,[],0,1e-7)
  keep=[]
  for f in ff:
   assert len(f)==3
   q=sum((vv[j]for j in f),Vector((0,0)))/3
   if not inside(q,poly)or any(inside(q,h)for h in holes):continue
   a,b,c=[vv[j]for j in f]
   if (b-a).cross(c-a)<0:f=f[::-1]
   keep.append(tuple(f))
  used=sorted({j for f in keep for j in f});ids={j:i for i,j in enumerate(used)};p=[vv[j]for j in used];n=len(p)
  v=[(q.x,q.y,base)for q in p]+[(q.x,q.y,zfun(q.x,q.y))for q in p];fs=[];edge={}
  for f in keep:
   f=tuple(ids[j]for j in f);fs.extend((tuple(reversed(f)),tuple(j+n for j in f)))
   for a,b in zip(f,f[1:]+f[:1]):
    key=tuple(sorted((a,b)))
    if key in edge:edge[key]=None
    else:edge[key]=(a,b,b+n,a+n)
  fs.extend(q for q in edge.values()if q is not None);self.add(v,fs)
  return sum(abs((vv[b]-vv[a]).cross(vv[c]-vv[a]))/2 for a,b,c in keep)
 def tube(self,a,b,r0,r1,n=12):
  a,b=Vector(a),Vector(b);ax=(b-a).normalized();u=ax.cross(Z)
  if u.length<.001:u=ax.cross(Vector((1,0,0)))
  u.normalize();v=ax.cross(u).normalized();vertices=[p+r*(u*math.cos(i*math.tau/n)+v*math.sin(i*math.tau/n))for p,r in((a,r0),(b,r1))for i in range(n)]
  self.add(vertices,[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n)for i in range(n)])
 def ellipsoid(self,p,s,seed):
  p=Vector(p);bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=14,v_segments=9,radius=1)
  bm.verts.index_update()
  for v in bm.verts:
   q=v.co.copy();w=1+.06*math.sin(q.x*5+seed)*math.cos(q.y*4-seed)
   v.co=p+Vector((q.x*s[0]*w,q.y*s[1]*w,q.z*s[2]*w))
  self.add([v.co.copy()for v in bm.verts],[tuple(v.index for v in f.verts)for f in bm.faces]);bm.free()
 def emit(self,c,name,mat):
  me=bpy.data.meshes.new(name);me.from_pydata(self.v,[],self.f);me.update();bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
  o=bpy.data.objects.new(name,me);c.objects.link(o);me.materials.append(mat);o[TAG]=True;o['依据']=SOURCE;return o
def geometry(scene):
 p,c,g,holes=outlines(scene);parts=[Mesh()for _ in NAMES]
 ar=[parts[0].solid(p,holes,lambda x,y:ramp(x,.12),BASE,True),parts[1].solid(c,[],lambda x,y:ramp(x,.14),BASE,True),parts[2].solid(g,[],lambda x,y:.063,BASE)]
 for j,((x,y,r,tr,h,cr),hole) in enumerate(zip(TREES,holes)):
  parts[3].solid(hole,[],lambda x,y:.07,BASE)
  parts[4].tube((x,y,.0695),(x+.04,y,1.65),tr,tr*.83)
  parts[5].tube((x+.04,y,1.65),(x+.12,y+.03,h-1.6),tr*.83,.045)
  for sign in(-1,1):
   parts[5].tube((x+.08,y,4.0),(x+sign*.75,y+.15,h-2.0),.052,.022,10)
  for k,(dx,dy,dz,scale)in enumerate(((0,0,0,1.),(-.64,.12,-.8,.79),(.63,.02,-1.,.77))):
   parts[6].ellipsoid((x+dx,y+dy,h-1.6+dz),(cr*scale,1.25*scale,1.80*scale),k+j*3)
 return parts,ar,holes
def material(name,rgb,rough=.86):
 m=bpy.data.materials.get(name)
 if m:return m
 m=bpy.data.materials.new(name);m.diffuse_color=(*rgb,1);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=m.diffuse_color;p.inputs['Roughness'].default_value=rough
 return m
def pre(scene):
 root=scene.objects[ROOT];assert root.get('档案编号')=='B014'
 dg=bpy.context.evaluated_depsgraph_get();gt=tree(scene.objects[GROUND],dg);wt=tree(scene.objects[OLDWEST],dg);et=tree(scene.objects[OLDPATH],dg);qt=tree(scene.objects[OLDPLAZA],dg);n=0
 p,c,g,h=outlines(scene)
 for poly in(p,g):
  # Existing real floor boundaries constrain the local unbuilt patch;
  # interior physical support is the original actual terrain, not fake plane.
  for x in(24.6,25.8,27.2,28.6,30.,31.4,32.8,34.2,35.3):
   for y in(225.2,227.1,228.8,230.2,231.0,232.0,233.3,234.6,235.8,237.1):
    if not inside((x,y),poly)or any(inside((x,y),q)for q in h):continue
    q=Vector((x,y,.30));r=gt.ray_cast(q,-Z,.5)[0];assert r is not None and abs(r.z+.02)<.0001
    for t in(wt,et,qt):assert t.ray_cast(q,-Z,.5)[0]is None
    n+=4
 for yy in(228.0,230.0,232.,234.5):
  p=wt.ray_cast(Vector((24.395,yy,.3)),-Z,.5)[0];assert p is not None and abs(p.z-.063)<.0001;n+=1
 for y in(225.0,227.,229.5):
  x=path_edge(scene,y);p=et.ray_cast(Vector((x+.025,y,.3)),-Z,.5)[0];assert p is not None;n+=1
 for x,y,rr,*_ in TREES:
  for dx in(-rr+.025,0,rr-.025):
   for dy in(-rr+.025,0,rr-.025):
    p=gt.ray_cast(Vector((x+dx,y+dy,.3)),-Z,.5)[0];assert p is not None and abs(p.z+.02)<.0001;n+=1
 return n
def apply(scene):
 assert not bpy.data.collections.get(GROUP);pre(scene);c=bpy.data.collections.new(GROUP);scene.collection.children.link(c);c['依据']=SOURCE;c['范围']='学14东北楼脚连续暖砖坪、弧石缘、与旧098/B022及096连贯灰石面、照片两实见树穴和低复杂度冠干。不猜树种、隐藏枝叶或临时物。'
 parts,ar,holes=geometry(scene)
 mats=(scene.objects[OLDWARM].data.materials[0],scene.objects[OLDSTONE].data.materials[0],scene.objects[OLDWEST].data.materials[0],material('学14东北096 · 暗土',(.105,.082,.054)),material('学14东北096 · 下段白灰树皮',(.62,.62,.56)),material('学14东北096 · 上段暖灰树皮',(.24,.20,.16)),material('学14东北096 · 低复杂度绿冠',(.18,.28,.10)))
 for p,name,m in zip(parts,NAMES,mats):p.emit(c,name,m)
 bpy.context.view_layer.update();return check(scene)
def check(scene):
 n=pre(scene);c=bpy.data.collections[GROUP];assert {o.name for o in c.objects}==set(NAMES);dg=bpy.context.evaluated_depsgraph_get()
 parts,ar,holes=geometry(scene);ts=[]
 for p,name in zip(parts,NAMES):
  o=scene.objects[name];assert o.get(TAG) and o.visible_get() and len(o.data.vertices)==len(p.v)
  assert all((o.matrix_world@v.co-q).length<.0001 for v,q in zip(o.data.vertices,p.v))
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges)and bm.calc_volume(signed=True)>0;bm.free();ts.append(tree(o,dg))
 p,curb,g,holes=outlines(scene);r=0
 for idx,poly in((0,p),(2,g)):
  for x in(24.65,25.8,27.2,28.6,30.,31.4,32.8,34.2,35.3):
   for y in(225.2,227.1,228.8,230.2,231.0,232.0,233.3,234.6,235.8,237.1):
    if not inside((x,y),poly)or any(inside((x,y),q)for q in holes):continue
    q=Vector((x,y,.29));a=ts[idx].ray_cast(q,-Z,.5)[0];z=ramp(x,.12)if idx==0 else .063
    # Variable ramp and triangulation differ only within its short transition.
    assert a is not None and abs(a.z-z)<.0003,(x,y,a,z)
    ok,b,_,_,o,_=scene.ray_cast(dg,q,-Z,distance=.5)
    assert ok and o.name==NAMES[idx] and abs(a.z-b.z)<.0002,(x,y,o.name if ok else None);r+=2
 for (x,y,rr,tr,h,cr),hole in zip(TREES,holes):
  for dx in(-rr+.03,0,rr-.03):
   for dy in(-rr+.03,0,rr-.03):
    q=Vector((x+dx,y+dy,.29));assert ts[0].ray_cast(q,-Z,.5)[0]is None
    a=ts[3].ray_cast(q,-Z,.5)[0];assert a is not None and abs(a.z-.07)<.0002;r+=2
  assert ts[4].ray_cast(Vector((x,y,.045)),Z,.10)[0]is not None
  assert ts[6].ray_cast(Vector((x,y,h+1)), -Z,5)[0]is not None;r+=2
 assert not ts[0].overlap(ts[1]) and not ts[0].overlap(ts[2]) and not ts[1].overlap(ts[2]),'distinct curb and apron surfaces'
 contacts=refs=collisions=0
 for o in scene.objects:
  if o.type!='MESH' or o.get(TAG) or o.hide_render or o.hide_viewport:continue
  bb=[o.matrix_world@Vector(q)for q in o.bound_box]
  for i,part in enumerate(parts):
   if any(max(q[k]for q in bb)<min(q[k]for q in part.v)or min(q[k]for q in bb)>max(q[k]for q in part.v)for k in range(3)):continue
   if o.name==SAT:assert satellite_overlay(o);refs+=1;continue
   q=ts[i].overlap(tree(o,dg))
   if o.name==GROUND and i in(0,1,2,3):
    assert q and abs(min(v.z for v in part.v)-BASE)<.0001;contacts+=1
   else:assert not q,(NAMES[i],o.name,len(q));collisions+=1
 assert contacts==4
 return {'new_meshes':7,'two_visible_tree_pits':len(TREES),'apron_area_m2':round(ar[0],3),'curb_area_m2':round(ar[1],3),'grey_connected_area_m2':round(ar[2],3),'old_physical_support_rays':n,'new_real_ground_void_rays':r,'physical_bvh_no_collision':collisions,'exact_ground_contacts':contacts,'reference_pairs':refs}
