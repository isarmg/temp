import bpy
from mathutils import Vector
sc=bpy.context.scene
r,=[o for o in sc.objects if o.get('档案编号')=='B014' and o.get('地图ID')=='w244249225']; print('root',r.name,r.location[:],r.matrix_world,[(s.material.name if s.material else '') for s in r.material_slots]); vs=[r.matrix_world@v.co for v in r.data.vertices];print('root z',min(v.z for v in vs),max(v.z for v in vs));print('roots',len(r.children_recursive))
for o in sc.objects:
 if o.type!='MESH':continue
 vs=[o.matrix_world@Vector(v) for v in o.bound_box]; mins=[min(v[i] for v in vs) for i in range(3)];maxs=[max(v[i] for v in vs) for i in range(3)]
 if mins[0]<35 and maxs[0]>0 and mins[1]<228 and maxs[1]>167 and maxs[2]>14.7:
  print(o.name,tuple(round(x,3) for x in mins),tuple(round(x,3) for x in maxs),o.hide_get(),o.hide_render,[(s.material.name if s.material else '') for s in o.material_slots])
