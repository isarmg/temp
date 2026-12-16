"""Check the two editable high sign objects on a saved integrated campus."""
import math
import bpy
from mathutils import Vector

s=bpy.context.scene
prefix="B023 · 西南石墩 · 高位"
root=next(o for o in s.objects if o.get("档案编号")=="B023")
found=[o for o in s.objects if o.name.startswith(prefix)]
assert len(found)==2, [o.name for o in found]
mesh=next(o for o in found if o.type=="MESH")
font=next(o for o in found if o.type=="FONT")
assert all(o.parent==root for o in found)
assert font.data.body=="Geosciences International Conference Centre"
a=math.atan(.04)
u,v=Vector((math.cos(a),math.sin(a),0)),Vector((-math.sin(a),math.cos(a),0))
c=Vector((-140.02,169.54,0))
for o in found:
    pts=[o.matrix_world @ Vector(p)-c for p in ([vv.co for vv in o.data.vertices] if o.type=="MESH" else o.bound_box)]
    assert all(-27.30 < u.dot(p) < -27.12 and 1.64 < v.dot(p) < 6.98 and 16 < p.z < 36 for p in pts),(o.name, [(u.dot(p),v.dot(p),p.z) for p in pts])
bpy.context.view_layer.update()
for y,z in ((4.80,32.4),(2.95,20),(4.85,26)):
    hit=s.ray_cast(bpy.context.evaluated_depsgraph_get(),c+u*(-27.23)+v*y+Vector((0,0,z)),u,distance=.20)
    assert hit[0] and "西南角石材" in hit[4].name, (y,z,hit[4])
assert any(o.name.startswith("B023 · 西门 · 地大国际会议中心") for o in s.objects)
print("B023 WEST HIGH SIGN: 2 additive editable nodes; 3 backing rays; old doorway label retained")
