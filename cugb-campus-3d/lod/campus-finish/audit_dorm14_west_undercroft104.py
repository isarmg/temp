import bpy,sys
from mathutils import Vector
sys.path.insert(0,sys.argv[-1])
import refine_dorm14_west_undercroft104 as r
s=bpy.context.scene;group=bpy.data.collections[r.GROUP]
def bounds(o):
 p=[o.matrix_world@Vector(x)for x in o.bound_box];return [(min(v[i]for v in p),max(v[i]for v in p))for i in range(3)]
def near(a,b):return all(x[0]<=y[1]+.001 and y[0]<=x[1]+.001 for x,y in zip(a,b))
bs={};added={};allowed={
 r.NAMES[0]:{"翼端横排封窗 · 竖扇.001","翼端横排封窗 · 横扇.001","翼端横排封窗 · 暗口.001","翼端横排封窗 · 外挑窗台.001","庭院首层 · 暖褐砌体基脚.001",r.WALL},
 r.NAMES[1]:{r.SKIRT}}

for a in group.objects:
 x=bounds(a);bt=r.bvh(a);checks=0;hits=[]
 for o in s.objects:
  if o.type!="MESH"or o.hide_render or o.get(r.TAG)or not near(x,bounds(o)):continue
  ot=bs.get(o.name)
  if ot is None:ot=bs[o.name]=r.bvh(o,True)
  h=bt.overlap(ot);checks+=1
  if h:hits.append((o.name,len(h)))
 assert {n for n,k in hits}<=allowed[a.name],(a.name,hits)
 added[a.name]=hits
 print(a.name,checks,hits,flush=True)
# Far remnant of old skirt: any existing overlap must already have occurred
# against the original first-floor single component and the still-present old
# neighbor geometry. No allowance for unrelated objects.
o=s.objects[r.SKIRT];sel,fp,n=r.selections(s)[r.SKIRT];idx={};v=[];f=[]
for i in sorted(sel):idx[i]=len(v);v.append(o.matrix_world@o.data.vertices[i].co)
for p in o.data.polygons:
 if p.index in fp:f.append(tuple(idx[i]for i in p.vertices))
from mathutils.bvhtree import BVHTree
prior=BVHTree.FromPolygons(v,f)
for n,current in added[r.NAMES[0]]:
 old=len(prior.overlap(bs[n]));assert old>0,(n,current,old)
 print("legacy skirt",n,old,current,flush=True)
assert set(n for n,k in added[r.NAMES[1]])=={r.SKIRT}
print("PASS ZERO UNRELATED COLLISIONS",flush=True)

