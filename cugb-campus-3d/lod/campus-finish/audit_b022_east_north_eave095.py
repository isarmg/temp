import bpy,sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0,sys.argv[-1])
import refine_b022_east_north_eave095 as r
s=bpy.context.scene;g=bpy.data.collections[r.GROUP];dg=bpy.context.evaluated_depsgraph_get()
def bounds(o):
 p=[o.matrix_world@Vector(x)for x in o.bound_box];return [(min(v[i]for v in p),max(v[i]for v in p))for i in range(3)]
def near(a,b):return all(x[0]<=y[1]+.001 and y[0]<=x[1]+.001 for x,y in zip(a,b))
def tree(o):
 ev=o.evaluated_get(dg);m=ev.data
 if not m.polygons:return None
 return BVHTree.FromPolygons([ev.matrix_world@v.co for v in m.vertices],[tuple(f.vertices)for f in m.polygons])
bs={}
for a in g.objects:
 t=r.bv(a);x=bounds(a);n=0;hits=[]
 for o in s.objects:
  if o.type!='MESH'or o.hide_render or o.hide_viewport or o.get(r.TAG)or not near(x,bounds(o)):continue
  if o.name not in bs:bs[o.name]=tree(o)
  b=bs[o.name]
  if not b:continue
  h=t.overlap(b);n+=1
  if h:hits.append((o.name,len(h)))
 print(a.name,n,hits,flush=True)
 if a.name.endswith('连续灰檐'):
  assert all(k in {'B022 · 北端','B022 · 主屋灰檐沿','B022 · 主屋整宽四坡红瓦','B022 · 东端翼墙 · 浅石挂面','B022 · 东端转角 · 暗芯','B022 · 东端转角 · 百叶包柱','B022 · 东端转角 · 叶片固件'} for k,v in hits),hits
 else: assert not hits,hits
print('PASS only established north wing eave contacts',flush=True)
