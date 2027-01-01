import bpy,sys,json,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent));sys.path.insert(1,sys.argv[-1]);import refine_dorm16_ne_walk087 as r
from refine_dorm16_north_stair087 import check as stair
from refine_dorm16_northwest_lawn119 import check as lawn
from refine_dorm16_ne_planters087 import check as planters
from refine_yaolan_sw_display import check as display
s=bpy.context.scene
old=(stair,lawn,planters,display)
def signatures():
 return {o.name:hashlib.sha256(repr((o.hide_render,o.hide_viewport,tuple(tuple(row)for row in o.matrix_world),o.parent.name if o.parent else None,[tuple(v.co)for v in o.data.vertices],[tuple(p.vertices)for p in o.data.polygons],[p.material_index for p in o.data.polygons],[m.name if m else None for m in o.data.materials],[(p.name,p.type)for p in o.modifiers])).encode()).hexdigest()for o in s.objects if o.type=='MESH' and not o.get(r.TAG)}
before=signatures();path=Path(__file__).parent/'signatures.json'
if bpy.data.collections.get(r.GROUP):assert before==json.loads(path.read_text());result=r.check(s)
else:
 initial=[f(s)for f in old];result=r.apply(s);assert before==signatures();path.write_text(json.dumps(before,ensure_ascii=False));bpy.ops.wm.save_as_mainfile(filepath=str(Path(__file__).parent/'walk-final.blend'),compress=True)
assert before==signatures();print('PASS',len(before),'OLD SIGS',json.dumps(result,ensure_ascii=False),'OLD CHECKS',json.dumps([f(s)for f in old],ensure_ascii=False),flush=True)
