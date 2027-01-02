import bpy,sys
from mathutils import Vector
sys.path.insert(0,sys.argv[-1])
import refine_dorm16_ne_glazed_return085 as r
s=bpy.context.scene;group=bpy.data.collections[r.GROUP];root,e,src,sel,fp=r.source(s)
def bounds(o):
 p=[o.matrix_world@Vector(x)for x in o.bound_box];return [(min(v[i]for v in p),max(v[i]for v in p))for i in range(3)]
def near(a,b):return all(x[0]<=y[1]+.001 and y[0]<=x[1]+.001 for x,y in zip(a,b))
bs={}
for a in group.objects:
 t=r.tree(a);x=bounds(a);checks=0;hits=[]
 for o in s.objects:
  if o.type!="MESH"or o.hide_render or o.hide_viewport or o.get(r.TAG)or not near(x,bounds(o)):continue
  b=bs.get(o.name)
  if b is None:b=bs[o.name]=r.tree(o,True)
  h=t.overlap(b);checks+=1
  if h:hits.append((o.name,len(h)))
 if a.name==r.NAMES[0]:assert hits==[(root.name,24)],hits
 else:assert not hits,(a.name,hits)
 print(a.name,checks,hits,flush=True)
print("PASS ONLY 24 EXPECTED ROOT SUPPORT PAIRS; NO UNRELATED OVERLAP",flush=True)

