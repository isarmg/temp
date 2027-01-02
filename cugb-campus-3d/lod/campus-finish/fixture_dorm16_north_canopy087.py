import bpy,sys
from pathlib import Path
p=Path(__file__).resolve().parent;src=Path(sys.argv[-1]);sys.path[:0]=[str(src),str(src.parent)]
from refine_dorm16_northwest_lawn119 import apply as lawn,GROUP as LAWN
from refine_dorm16_north_stair087 import apply as stair,GROUP as STAIR
s=bpy.context.scene
if not bpy.data.collections.get(LAWN):print('LAWN',lawn(s),flush=True)
if not bpy.data.collections.get(STAIR):print('STAIR',stair(s),flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(p/'base.blend'),compress=True)
