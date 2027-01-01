import bpy,sys,json
from pathlib import Path
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P))
from refine_b012_roof_boxes import *
s=bpy.context.scene
# append fixture drops per-view-layer hide_set on old cutters; restore only the originally non-rendered Boolean operands.
for o in s.objects:
 for m in o.modifiers:
  if m.type=='BOOLEAN' and m.object and m.object.hide_render:m.object.hide_set(True)
bpy.context.view_layer.update()
if COL not in bpy.data.collections:
 before={o.name:(len(o.data.vertices),len(o.data.polygons),tuple(o.matrix_world.translation),tuple(m.name for m in o.modifiers)) for o in s.objects if o.type=='MESH'}
 result=apply_b012_roof_boxes(s,s.collection)
 for name,v in before.items():
  o=s.objects[name];assert (len(o.data.vertices),len(o.data.polygons),tuple(o.matrix_world.translation),tuple(m.name for m in o.modifiers))==v
 print('old mesh/signature count',len(before),flush=True)
 bpy.ops.wm.save_as_mainfile(filepath=str(P/'b012-roof-boxes-tested.blend'))
else:result=check_b012_roof_boxes(s)
print(json.dumps(result,ensure_ascii=False),flush=True)
