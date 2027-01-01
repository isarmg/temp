"""B014 SE corner: real warm paving turn and curved low stone edge, connected to prior straight strip."""
import bpy,bmesh,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import tessellate_polygon
from refine_dorm14_south_paving114 import check as old_south
from refine_dorm9_se_lower2025 import satellite_overlay
GROUP='学14东南角114 · 暖砖转角与圆顺石缘'
TAG='学14东南角114转角铺面'
P1='https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820833/imgs/mobile_r.jpg'
P2='https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820834/imgs/mobile_b.jpg'
P3='https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820824/imgs/mobile_r.jpg'
SLAB='学14南路114 · 连续窄砖步带';CURB='学14南路114 · 贴边浅石缘'
GRASS='学9／学15西侧 · 证据范围内草带';GROUND='OSM 校园地表'
ROOT='B014 · 学14楼 · w244249225'
C=Vector((33.088,168.005,0));U=(C-Vector((1.731,167.072,0))).normalized();Z=Vector((0,0,1));N=Z.cross(U)
TOP=.09;BASE=-.021;S0=-.216
def w(s,d,z):return C+s*U+d*N+z*Z
def local(p):return ((p-C).dot(U),(p-C).dot(N))
def bvh(o,dg):
 eo=o.evaluated_get(dg);return BVHTree.FromPolygons([eo.matrix_world@v.co for v in eo.data.vertices],[tuple(p.vertices)for p in eo.data.polygons],all_triangles=False)
def grass_edge(scene,d):
 o=scene.objects[GRASS];v=[local(o.matrix_world@p.co) for p in o.data.vertices];ss=[]
 for e in o.data.edges:
  a,b=(v[i]for i in e.vertices)
  if (a[1]<=d<=b[1] or b[1]<=d<=a[1]) and abs(a[1]-b[1])>1e-7:
   s=a[0]+(d-a[1])*(b[0]-a[0])/(b[1]-a[1])
   if 1.8<s<3:ss.append(s)
 assert ss
 return min(ss)
def arc(scene,t,offset=0.):
 # Tangent starts along the old straight edge and finishes adjacent to the
 # grass strip. The shape is a visually fitted cubic, not surveyed radius.
 endd=1.45;ends=grass_edge(scene,endd)-.035
 p0=Vector((S0,-1.32));p1=Vector((.9,-1.32));p2=Vector((ends,-.05));p3=Vector((ends,endd))
 p=(1-t)**3*p0+3*t*(1-t)**2*p1+3*t*t*(1-t)*p2+t**3*p3
 tangent=(3*(1-t)**2*(p1-p0)+6*t*(1-t)*(p2-p1)+3*t*t*(p3-p2)).normalized()
 return tuple(p+Vector((-tangent.y,tangent.x))*offset)
def outlines(scene):
 outer=[arc(scene,i/24)for i in range(25)]
 edgeinner=[arc(scene,i/24,.13)for i in range(25)]
 paveouter=[arc(scene,i/24,.1325)for i in range(25)]
 pave=paveouter+[(.205,1.45),(.205,.22),(.045,-.015),(S0,-.015)]
 curb=outer+edgeinner[::-1]
 return pave,curb
def geom(poly):
 if sum(a[0]*b[1]-a[1]*b[0]for a,b in zip(poly,poly[1:]+poly[:1]))<0:poly=poly[::-1]
 n=len(poly);p=[Vector((s,d,0))for s,d in poly];v=[w(s,d,z)for z in(TOP,BASE)for s,d in poly];f=[]
 for tri in tessellate_polygon([p]):
  ix=tuple(k if isinstance(k,int)else p.index(k)for k in tri)
  f.extend((ix,tuple(n+i for i in ix[::-1])))
 for i in range(n):
  j=(i+1)%n;f.append((i,n+i,n+j,j))
 return v,f
def pre(scene):
 old_south(scene);root=scene.objects[ROOT];assert (root.get('档案编号'),root.get('地图ID'))==('B014','w244249225')
 assert min((Vector((p.x,p.y,0))-C).length for p in [root.matrix_world@v.co for v in root.data.vertices])<.002
 dg=bpy.context.evaluated_depsgraph_get();t0=bvh(scene.objects[SLAB],dg);t1=bvh(scene.objects[CURB],dg);ground=bvh(scene.objects[GROUND],dg);grass=bvh(scene.objects[GRASS],dg);n=0
 for d in(-.03,-.3,-.6,-.9,-1.17):
  p=t0.ray_cast(w(-.4,d,.3),-Z,.6)[0];assert p is not None and abs(p.z-TOP)<.0001;n+=1
  p=t0.ray_cast(w(S0+.002,d,.3),-Z,.6)[0];assert p is None;n+=1
 for d in(-1.22,-1.27,-1.31):
  p=t1.ray_cast(w(-.4,d,.3),-Z,.6)[0];assert p is not None and abs(p.z-TOP)<.0001
  assert t1.ray_cast(w(S0+.002,d,.3),-Z,.6)[0]is None;n+=2
 for i in range(1,24):
  t=i/24
  for off in(.025,.103,.18,.27):
   s,d=arc(scene,t,off);p=ground.ray_cast(w(s,d,.3),-Z,.6)[0];assert p is not None and abs(p.z+.02)<.001
   assert grass.ray_cast(w(s,d,.3),-Z,.6)[0]is None;n+=2
 e=grass_edge(scene,1.45);p=grass.ray_cast(w(e+.015,1.45,.3),-Z,.6)[0];assert p is not None and abs(p.z-.052)<.001;n+=1
 return n
def apply(scene):
 assert not bpy.data.collections.get(GROUP);pre(scene);c=bpy.data.collections.new(GROUP);scene.collection.children.link(c);c['来源']=P1+' ; '+P2+' ; '+P3;c['范围']='原暖砖步带东端向学14东南角穿接短坪与圆顺石缘；实景估配非测绘，原路、草带、树与百叶罩不动。'
 for poly,label,mat in zip(outlines(scene),('转角暖砖连续坪','圆顺浅石沿'),(scene.objects[SLAB].data.materials[0],scene.objects[CURB].data.materials[0])):
  v,f=geom(poly);m=bpy.data.meshes.new(GROUP+' · '+label);m.from_pydata(v,[],f);m.update();bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(m);bm.free();o=bpy.data.objects.new(m.name,m);c.objects.link(o);m.materials.append(mat);o[TAG]=label
 bpy.context.view_layer.update();return check(scene)
def check(scene):
 nr=pre(scene);c=scene.collection.children[GROUP];assert len(c.objects)==2
 obs=[next(o for o in c.objects if o.get(TAG)==l)for l in('转角暖砖连续坪','圆顺浅石沿')]
 dg=bpy.context.evaluated_depsgraph_get();ts=[];allv=[];area=[]
 for o,poly,key in zip(obs,outlines(scene),(SLAB,CURB)):
  v,f=geom(poly);assert o.type=='MESH' and not o.hide_render and not o.hide_viewport and len(o.data.vertices)==len(v) and all((o.matrix_world@p.co-q).length<.00008 for p,q in zip(o.data.vertices,v))
  assert o.data.materials[0]==scene.objects[key].data.materials[0]
  bm=bmesh.new();bm.from_mesh(o.data)
  try:assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0;area.append(bm.calc_volume(signed=True)/(TOP-BASE))
  finally:bm.free()
  ts.append(bvh(o,dg));allv+=v
 pave,edge=ts;r=0
 for i in range(1,24):
  t=i/24
  for off,tree in((.04,edge),(.095,edge),(.19,pave),(.27,pave)):
   s,d=arc(scene,t,off);p=tree.ray_cast(w(s,d,.3),-Z,.6)[0];assert p is not None and abs(p.z-TOP)<.001;r+=1
  s,d=arc(scene,t,-.024)
  for tree in ts:assert tree.ray_cast(w(s,d,.3),-Z,.6)[0]is None;r+=1
 for s,d in((-.18,-.8),(.05,-.4),(.3,.1),(.65,.4),(1.0,.8),(1.1,1.2),(.45,1.3)):
  p=pave.ray_cast(w(s,d,.3),-Z,.6)[0];assert p is not None and abs(p.z-TOP)<.001;r+=1
 lo=[min(p[i]for p in allv)for i in range(3)];hi=[max(p[i]for p in allv)for i in range(3)];nc=0
 for old in scene.objects:
  if old in obs or old.type!='MESH' or old.hide_render or old.hide_viewport:continue
  bb=[old.matrix_world@Vector(v)for v in old.bound_box]
  if any(max(p[i]for p in bb)<lo[i]-1e-4 or min(p[i]for p in bb)>hi[i]+1e-4 for i in range(3)):continue
  if old.name=='S2B_50TMK_20260923_0_L2A' and satellite_overlay(old):continue
  t=bvh(old,dg);a,b=[tr.overlap(t)for tr in ts]
  if old.name==GROUND:assert a and b
  else:assert not a and not b,(old.name,len(a),len(b))
  nc+=1
 assert not pave.overlap(edge)
 return {'new_meshes':2,'paved_corner_area_m2':round(area[0],3),'curb_area_m2':round(area[1],3),'old_straight_ground_grass_rays':nr,'new_curved_edge_paving_rays':r,'local_bvh_neighbor_checks':nc,'old_corridor_lawn_preserved':True}
