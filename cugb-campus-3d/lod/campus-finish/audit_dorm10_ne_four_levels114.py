import bpy,sys
from collections import defaultdict
sys.path.insert(0,sys.argv[-1])
import refine_dorm10_ne_four_levels114 as r
s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get()
def bounds(o):
 pts=[o.matrix_world@__import__('mathutils').Vector(x) for x in o.bound_box]
 return [(min(v[i] for v in pts),max(v[i] for v in pts))for i in range(3)]
def near(x,y):
 return all(a[0]<=b[1]+.001 and b[0]<=a[1]+.001 for a,b in zip(x,y))
G=bpy.data.collections[r.GROUP];bvs={};allhits={}
allowed={"浅灰腰线 · 层梁":{"B015 · 学10楼 · w244249226","北面暖砖墙薄壳","浅灰立筋 · 砖面网架"},"北面窗侧可见外机 · 布点估设 · 外露回路线示":{"浅灰立筋 · 砖面网架"}}

for a in G.objects:
 av=r.bvh_from(a);x=bounds(a)
 hits=[]
 for b in s.objects:
  if b==a or b.get(r.TAG) or b.type!="MESH"or b.hide_render or not near(x,bounds(b)):continue
  bv=bvs.get(b.name)
  if bv is None:bv=bvs[b.name]=r.bvh_from(b,True)
  ix=av.overlap(bv)
  if ix:hits.append((b.name,len(ix)))
 name=a.get('原对象');allhits[name]=hits
 assert {n for n,count in hits}<=allowed.get(name,set()),(name,hits)
 print(name,hits)
# The one surviving old estimated AC return-wire/column contact was not
# introduced by this vertical fit. Compare the actual old retained components.
name="北面窗侧可见外机 · 布点估设 · 外露回路线示"
o=s.objects[name];sel,faces,moves,n=r.spec(s)[name]
vv=[];idx={};ff=[]
for i in sorted(sel):
 if moves[i] is None:continue
 idx[i]=len(vv);vv.append(o.matrix_world@o.data.vertices[i].co)
for f in o.data.polygons:
 if f.index in faces and all(i in idx for i in f.vertices):ff.append(tuple(idx[i]for i in f.vertices))
old=__import__('mathutils.bvhtree',fromlist=['BVHTree']).BVHTree.FromPolygons(vv,ff,all_triangles=False)
cols=bvs["浅灰立筋 · 砖面网架"]
prior=len(old.overlap(cols));current=allhits[name][0][1]
assert prior>=current and current>0,(prior,current)
print("LEGACY WIRE-COLUMN CONTACT",prior,current,"NO UNRELATED OVERLAPS",flush=True)

