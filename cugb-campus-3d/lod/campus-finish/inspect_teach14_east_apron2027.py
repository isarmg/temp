import bpy
from mathutils import Vector
s=bpy.context.scene;d=bpy.context.evaluated_depsgraph_get()
for o in s.objects:
 if o.get('档案编号')in('B105','B020'):print('ROOT',o.name,tuple(o.matrix_world.translation),o.get('地图ID'))
 if o.type=='MESH'and (o.name.startswith('B105 · 东入口') or '阶梯教室 · 西' in o.name or o.name=='residential · w437731463'):
  p=[o.matrix_world@v.co for v in o.data.vertices];print('OBJ',o.name,len(p),[[round(min(v[i]for v in p),4),round(max(v[i]for v in p),4)]for i in range(3)],o.parent.name if o.parent else None,[m.name for m in o.data.materials])
for y in [226,229,232,235,237,239,241,243,245,247,249,251,253,255,257,259]:
 print('Y',y,end=' ')
 for x in [202,203,204,204.5,205,205.5,206,206.5,207,208,209,210,211,212,213.5]:
  h,q,_,_,o,_=s.ray_cast(d,Vector((x,y,.20)),Vector((0,0,-1)),distance=.32)
  print(f'{x}:{o.name if h else "NONE"}/{q.z:.3f}',end=';')
 print()
