import bpy
from mathutils import Vector
s=bpy.context.scene
for o in s.objects:
 if o.type!='MESH':continue
 p=[o.matrix_world@Vector(c) for c in o.bound_box];lim=[(min(v[i] for v in p),max(v[i] for v in p)) for i in range(3)]
 if lim[0][1]<201.0 or lim[0][0]>214 or lim[1][1]<226 or lim[1][0]>261 or lim[2][1]<-.04 or lim[2][0]>2.1:continue
 print('NEAR',o.name,[[round(n,3)for n in j]for j in lim],o.parent.name if o.parent else None,flush=True)
