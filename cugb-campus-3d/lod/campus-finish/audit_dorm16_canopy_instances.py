import bpy,sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path[:0]=[sys.argv[-1],sys.argv[-1]+'/..']
import refine_dorm16_north_canopy087 as r
s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get();ob=s.objects[r.NAME]
t=r.tree(ob,dg);p=[ob.matrix_world@Vector(x)for x in ob.bound_box];count=0
for inst in dg.object_instances:
 o=inst.object
 if not inst.is_instance or o.type!='MESH':continue
 q=[inst.matrix_world@Vector(x)for x in o.bound_box]
 if any(max(v[k]for v in q)<min(v[k]for v in p)or min(v[k]for v in q)>max(v[k]for v in p)for k in range(3)):continue
 b=BVHTree.FromPolygons([inst.matrix_world@v.co for v in o.data.vertices],[tuple(f.vertices)for f in o.data.polygons]);assert not t.overlap(b),(o.name,inst.persistent_id);count+=1
print('PASS actual nearby old instance overlap',count,flush=True)
