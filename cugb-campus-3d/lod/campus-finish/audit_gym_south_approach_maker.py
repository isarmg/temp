import bpy,sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path[:0]=[sys.argv[-1],sys.argv[-1]+"/.."]
import refine_gym_south_approach_maker as r
s=bpy.context.scene;d=bpy.context.evaluated_depsgraph_get();c=s.collection.children[r.GROUP]
def bounds(o,M=None):
 q=[(M or o.matrix_world)@Vector(p)for p in o.bound_box]
 return [(min(p[i]for p in q),max(p[i]for p in q))for i in range(3)]
def near(a,b):return all(x[0]<=y[1]+.001 and y[0]<=x[1]+.001 for x,y in zip(a,b))
def bvh(o,M=None):return BVHTree.FromPolygons([(M or o.matrix_world)@v.co for v in o.data.vertices],[tuple(f.vertices)for f in o.data.polygons])
for a in c.objects:
 t=bvh(a);bb=bounds(a);count=0;hits=[]
 for o in s.objects:
  if o.type!='MESH' or o.name in c.objects or o.hide_render or o.hide_viewport or not near(bb,bounds(o)):continue
  q=o.evaluated_get(d);h=t.overlap(bvh(q));count+=1
  if h:hits.append((o.name,len(h)))
 for inst in d.object_instances:
  o=inst.object
  if not inst.is_instance or o.type!='MESH' or not near(bb,bounds(o,inst.matrix_world)):continue
  h=t.overlap(bvh(o,inst.matrix_world));count+=1
  if h:hits.append(('instance:'+o.name,len(h)))
 print(a.name,count,hits,flush=True)
 assert all(n in {r.ROAD,r.OLD_SLAB,r.STAIRS+'入口近端石坪'}for n,k in hits),hits
print('PASS no unrelated visible mesh or instance collisions',flush=True)
