"""B028 west half of the north facade: evidenced low fenced grass and short paving."""
import bpy,bmesh,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_dorm16_north import frame
from refine_dorm16_east_south import check as old_east_check
from refine_dorm9_se_lower2025 import satellite_overlay
from refine_yaolan_sw_display import Parts as Panel
GROUP='学16北墙西段119 · 木栅草地'
TAG='学16北墙西段119草缘'
P1='https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820838/imgs/mobile_f.jpg'
P2='https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820838/imgs/mobile_r.jpg'
P3='https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820806/imgs/mobile_f.jpg'
SOURCE=' ; '.join((P1,P2,P3))
A,B=.60,12.67;BACK=.341;D=3.70;CURB=.14;WALKEND=6.40
BASE=-.0205;GZ=.12;CZ=.14;WZ=.05
NAMES=tuple('学16北墙119 · '+k for k in('草地','连续低石缘','浅灰步行段','透空木竖条','双横木'))
MATKEYS=('grass','curb','walk','wood','wood')
Z=Vector((0,0,1))
GROUND='OSM 校园地表';SAT='S2B_50TMK_20260923_0_L2A'
def face(scene):
 root,fs=frame(scene);f=fs['北面'];assert f.length>25 and abs(f.a.x-89.516)<.002;return f
def tree(o,dg=None):
 e=o.evaluated_get(dg)if dg else o
 return BVHTree.FromPolygons([e.matrix_world@v.co for v in e.data.vertices],[tuple(p.vertices)for p in e.data.polygons],all_triangles=False)
def sample(f,s,d,z):return f.point(s,d,z)
def pre(scene):
 f=face(scene);dg=bpy.context.evaluated_depsgraph_get()
 gt=tree(scene.objects[GROUND],dg);sat=scene.objects.get(SAT)
 if sat:assert satellite_overlay(sat)
 n=0
 # Probe physical native terrain throughout the actual untouched old plot;
 # use real old objects, not a synthetic ground below the new elements.
 for s in(A+.08,1.3,2.5,3.8,5.1,6.4,7.7,9.,10.3,11.6,B-.08):
  for d in(BACK+.06,.8,1.5,2.2,2.9,3.65,3.80,4.3,5.3,6.3):
   q=f.point(s,d,.20);p=gt.ray_cast(q,-Z,.30)[0]
   assert p is not None and abs(p.z+.02)<.0001;n+=1
 # Explicitly preserve old 087 eastern corner and frontage: independent area.
 old=scene.objects['学16北角087 · 连续草地'];bb=[old.matrix_world@Vector(p)for p in old.bound_box]
 assert min(p.x for p in bb)>109.7 and f.point(B,D,0).x<102.3
 return f,n
def geometry(f):
 turf,curb,walk,pick,rail=(Panel()for _ in NAMES)
 def rect(g,s0,s1,d0,d1,z0,z1):
  g.slab([f.point(s,d,0)for s,d in((s0,d0),(s1,d0),(s1,d1),(s0,d1))],z0,z1)
 rect(turf,A+CURB,B,BACK,D,BASE,GZ)
 rect(curb,A,B,D,D+CURB,BASE,CZ)
 # West return visible at119/r; only the low stone turn and this short run.
 rect(curb,A,A+CURB,BACK,D,BASE,CZ)
 rect(walk,A,B,D+CURB,WALKEND,BASE,WZ)
 rows=[]
 for is_return,start,end in((False,A+.20,B-.08),(True,BACK+.37,D-.205)):
  n=int((end-start)/.156)+1
  locs=[]
  for j in range(n):
   p=start+(end-start)*j/max(n-1,1)
   locs.append((A+.20,p)if is_return else(p,D-.105))
  rows.append(locs)
  for s,d in locs:
   w=.058;depth=.040;k=len(pick.v);ring=[(-w/2,GZ-.006),(w/2,GZ-.006),(w/2,.392),(0,.435),(-w/2,.392)]
   vv=[]
   for t in(-depth/2,depth/2):
    for u,z in ring:
     x,y=(s+t,d+u)if is_return else(s+u,d+t)
     vv.append(f.point(x,y,z))
   pick.add(vv,[tuple(range(5)),tuple(reversed(range(5,10)))]+[(j,(j+1)%5,(j+1)%5+5,j+5)for j in range(5)])
  for z in(.192,.307):
   if is_return:rect(rail,A+.180,A+.220,start,D-.125,z,z+.034)
   else:rect(rail,start,end,D-.125,D-.085,z,z+.034)
 return (turf,curb,walk,pick,rail),rows
def apply(scene):
 assert not bpy.data.collections.get(GROUP);f,n=pre(scene)
 c=bpy.data.collections.new(GROUP);scene.collection.children.link(c);c['依据']=SOURCE;c['范围']='学16北墙西侧长窗前约12.07m低木栅草缘、可辨西短回边和相邻灰砖段；东角原屏花岛保留，未知中部入口和步道接续不推断。'
 parts,rows=geometry(f)
 for p,name,k in zip(parts,NAMES,MATKEYS):
  o=p.emit(c,name,k);o[TAG]=True;o['依据']=SOURCE
 bpy.context.view_layer.update();return check(scene)
def check(scene):
 f,n=pre(scene);c=bpy.data.collections[GROUP];assert {o.name for o in c.objects}==set(NAMES);dg=bpy.context.evaluated_depsgraph_get()
 parts,rows=geometry(f);trees=[]
 for name,p in zip(NAMES,parts):
  o=scene.objects[name];assert o.get(TAG) and o.visible_get() and len(o.data.vertices)==len(p.v)
  assert all((o.matrix_world@v.co-Vector(q)).length<.00011 for v,q in zip(o.data.vertices,p.v))
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges)and bm.calc_volume(signed=True)>0;bm.free();trees.append(tree(o,dg))
 actual=0
 def hit(s,d,z,target,value):
  nonlocal actual
  p=trees[target].ray_cast(f.point(s,d,z),-Z,.80)[0]
  assert p is not None and abs(p.z-value)<.0002
  actual+=1
  # Start below the authenticated .32 overlay for actual ground surfaces;
  # pickets rise above the reference overlay; their apex is the actual first hit.
  if target in(0,1,2,3):
   yes,q,_,_,o,_=scene.ray_cast(dg,f.point(s,d,.65 if target==3 else .29),-Z,distance=.42)
   assert yes and o.name==NAMES[target] and abs(q.z-value)<.0002,(s,d,o.name if yes else None)
   actual+=1
 for j in range(15):
  s=A+CURB+.15+(B-A-CURB-.23)*j/14
  hit(s,.85,.29,0,GZ);hit(s,2.5,.29,0,GZ);hit(s,D+.06,.29,1,CZ);hit(s,D+.6,.29,2,WZ)
 for r,locs in enumerate(rows):
  for s,d in locs:
   hit(s,d,.65,3,.435)
  for (s0,d0),(s1,d1) in zip(locs,locs[1:]):
   s=(s0+s1)/2;d=(d0+d1)/2
   near=f.point(s-.30,d,.378)if r else f.point(s,d+.30,.378)
   direction=f.u if r else -f.out
   assert trees[3].ray_cast(near,direction,.6)[0]is None
   for z in(.208,.322):
    q=f.point(s-.30,d,z)if r else f.point(s,d+.30,z)
    assert trees[4].ray_cast(q,direction,.6)[0]is not None
   actual+=3
 # No other physical objects may be intersected; explicitly allow native
 # terrain at -0.02 and exact nonphysical reference layer (and nothing else).
 collisions=refs=ground=0
 # These native vertices and the evaluated depsgraph do not change during
 # the loop. Compute the exact same Vector-based bounds once per new part.
 def bounds(vs):return tuple((min(q[k]for q in vs),max(q[k]for q in vs))for k in range(3))
 part_bounds=[bounds([Vector(q)for q in p.v])for p in parts]
 for o in scene.objects:
  if o.type!='MESH' or o.get(TAG) or o.hide_render or o.hide_viewport:continue
  bb=bounds([o.matrix_world@Vector(q)for q in o.bound_box]);ot=None
  for i,(name,lim) in enumerate(zip(NAMES,part_bounds)):
   if any(bb[k][1]<lim[k][0]or bb[k][0]>lim[k][1]for k in range(3)):continue
   if o.name==SAT:assert satellite_overlay(o);refs+=1;continue
   if ot is None:ot=tree(o,dg)
   x=trees[i].overlap(ot)
   if o.name==GROUND and i in(0,1,2):
    assert x and abs(lim[2][0]-BASE)<.0001;ground+=1
   else:assert not x,(name,o.name,len(x));collisions+=1
 assert ground==3
 oc=old_east_check(scene)
 return {'new_meshes':5,'grass_m2':round((B-A-CURB)*(D-BACK),3),'new_fence_length_m':round(B-A+D-BACK,3),'pickets':sum(len(q)for q in rows),'native_ground_rays':n,'new_actual_and_gap_rays':actual,'physical_bvh_clear':collisions,'overlay_pairs':refs,'native_ground_contacts':ground,'old_east_parts':len(oc.objects)}
