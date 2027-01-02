import bpy,sys
from pathlib import Path
p=Path(__file__).resolve().parent
sys.path[:0]=[str(p),sys.argv[-1]]
import refine_b016_nw_grass_core_2027 as r
import refine_library_west_paving as old
s=bpy.context.scene
if bpy.data.collections.get(old.COL): old.check(s)
else:old.apply(s)
assert old.check(s)==737
print('PASS new grass after old paving',r.check(s))
