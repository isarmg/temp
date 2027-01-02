import bpy,sys,gzip,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
src=Path(sys.argv[-1]);sys.path.insert(0,str(src))
import refine_staff_library_platform095 as r
s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get();g=bpy.data.collections[r.GROUP];p,=g.objects;_,obs=r.targets(s)
def bounds(o):
 q=[o.matrix_world@Vector(v)for v in o.bound_box];return [(min(x[i]for x in q),max(x[i]for x in q))for i in range(3)]
def near(a,b):return all(x[0]<=y[1]+.001 and y[0]<=x[1]+.001 for x,y in zip(a,b))
def tree(o):
 ev=o.evaluated_get(dg);m=ev.to_mesh()
 if not m or not m.polygons:
  if m:ev.to_mesh_clear()
  return None
 t=BVHTree.FromPolygons([ev.matrix_world@v.co for v in m.vertices],[tuple(f.vertices)for f in m.polygons]);ev.to_mesh_clear();return t
base=tree(p);bb=bounds(p);hits=[];checks=0
for o in s.objects:
 if o==p or o.type not in ('MESH','FONT') or o.hide_render or o.hide_viewport or not near(bb,bounds(o)):continue
 t=tree(o)
 if not t:continue
 n=base.overlap(t);checks+=1
 if n:hits.append((o.name,len(n)))
print('platform',checks,hits,flush=True)
expected={'B022 · 侧翼接道','B022 · 柱座','B022 · 东边木色柱','B022 · 廊下浅柜','B022 · 柜体蓝侧板','B022 · 柜侧暗窗'}
assert all(k in expected for k,v in hits),hits
# Check lifted fixture versus unrelated original architecture, old fixtures
# except the same shifted assembly and new plinth. No unrelated physical
# penetration (same-assembly historical contacts unchanged).
bs={};new=set(obs+[p])
for a in obs:
 t=tree(a);b=bounds(a);n=0;hits=[]
 for o in s.objects:
  if o in new or o.type not in ('MESH','FONT') or o.hide_render or o.hide_viewport or not near(b,bounds(o)):continue
  if o.name not in bs:bs[o.name]=tree(o)
  q=bs[o.name]
  if not q:continue
  h=t.overlap(q);n+=1
  if h:hits.append((o.name,len(h)))
 assert not hits,(a.name,hits)
 print(a.name,n,hits,flush=True)
print('PASS only expected physical footing and underlying stone contact, no unrelated collision',flush=True)
