import bpy,sys
from pathlib import Path
p=Path('campus-recover-0102/stage97-99/cugb-campus-3d').resolve()
sys.path[:0]=[str(Path('b036-realign-new').resolve()),str(p/'lod/campus-finish'),str(p/'lod'),str(p)]
import refine_b036_north_portal2027 as a
s=bpy.context.scene
q=s.objects['北门 · 四级石板踏步'];v=q.data.vertices[0];x=v.co.x
v.co.x+=.005;q.data.update()
try:
 a.check(s)
except AssertionError:print('old native vertex mutation rejected',flush=True)
else:raise AssertionError('old mutation accepted')
finally:v.co.x=x;q.data.update()
class Expected(Exception):pass
try:
 with a.history(s):raise Expected()
except Expected:print('history exception restores current flags',flush=True)
else:raise AssertionError
r=s.objects[a.P+'东侧连续实坡']; orig=r.location.z;r.location.z+=.04;bpy.context.view_layer.update()
try:
 a.check(s)
except AssertionError:print('incorrect actual slope elevation rejected',flush=True)
else:raise AssertionError
finally:r.location.z=orig;bpy.context.view_layer.update()
print('RESTORED',a.check(s),flush=True)
