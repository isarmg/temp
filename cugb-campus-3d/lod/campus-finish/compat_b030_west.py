import bpy,sys
from pathlib import Path
p=Path(__file__).resolve().parent;sys.path[:0]=[str(p),sys.argv[-1]]
import refine_b030_east_mid_2027 as a
import refine_b030_west_mid_2027 as b
s=bpy.context.scene
if bpy.data.collections.get(b.COL): old=b.check_b030_west_mid_2027(s)
else:old=b.apply_b030_west_mid_2027(s)
assert old==b.check_b030_west_mid_2027(s)
print('PASS OLD WEST',old)
print('PASS EAST AFTER WEST',a.check(s))
