import ast,bpy,sys,hashlib,contextlib
from pathlib import Path
from bpy_extras.object_utils import world_to_camera_view
p=Path('campus-recover-0102/stage97-99/cugb-campus-3d').resolve()
sys.path[:0]=[str(Path('b036-realign-new').resolve()),str(p/'lod/campus-finish'),str(p/'lod'),str(p)]
import refine_b036_north_portal2027 as a
from refine_dining_b036 import VIEWS as DINING_VIEWS
import refine_b036_southeast_arc as se
source=(p/'lod/campus-finish/verify_integrated.py').read_text()
fn=next(n for n in ast.parse(source).body if isinstance(n,ast.FunctionDef) and n.name=='check_dining_views')
print('OLD_FUNCTION_SHA256',hashlib.sha256(ast.get_source_segment(source,fn).encode()).hexdigest())
exec(compile(ast.Module(body=[fn],type_ignores=[]),'verify_integrated.py','exec'))
s=bpy.context.scene
names=[DINING_VIEWS[k][0] for k in ('dining-north','dining-plaza')]
with bpy.data.libraries.load(str(Path('campus-ci-repair-0102/official15.blend').resolve()),link=False) as (src,dst):
 assert all(n in src.objects for n in names)
 dst.objects=[n for n in names if n not in s.objects]
for o in dst.objects:s.collection.objects.link(o);print('APPENDED_ORIGINAL_CAMERA',o.name,tuple(o.location),o.data.lens)
bpy.context.view_layer.update()
import check_b036_camera_history as q
print('HISTORICAL',q.legacy_views(check_dining_views,s),flush=True)
print('CURRENT',q.current_views(s),flush=True)
try:
 with q.east_arc_history(s):
  raise ValueError('intentional history exit')
except ValueError:pass
else:raise AssertionError('exception not reraised')
print('POST_EXCEPTION_CURRENT',q.current_views(s),flush=True)
print('POST_EXCEPTION_NORTH',a.check(s),flush=True)
print('POST_EXCEPTION_SE',a.legacy_check(se.check,s),flush=True)
import check_dining_b036 as d
def counts():
 owner,=[o for o in s.objects if o.get('档案编号')=='B036']
 group,=[g for g in s.collection.children_recursive if g.name.startswith('11 · B036 餐饮中心')]
 parts=list(group.all_objects)
 legacy=[o for o in owner.children_recursive if o not in parts and o.type=='MESH']
 return {'original_group_meshes':sum(o.type=='MESH' for o in parts),'original_group_fonts':sum(o.type=='FONT' for o in parts),
 'original_group_visible_meshes':sum(o.type=='MESH' and not o.hide_render and not o.hide_viewport for o in parts),
 'new_arc_meshes':sum(o.type=='MESH' for o in bpy.data.collections[se.COL].objects),
 'hidden_parent_legacy_meshes':sum(o.hide_render and o.hide_viewport for o in legacy),'parent_legacy_meshes':len(legacy),
 'east_arc_archive_count':len(bpy.data.collections[se.ARCHIVE].objects)}
with a.history(s):
 result=d.check(s);n=counts()
 assert (n['original_group_meshes'],n['original_group_visible_meshes'],n['new_arc_meshes'],n['hidden_parent_legacy_meshes'],n['parent_legacy_meshes'])==(48,48,30,10,10)
 assert result['new_meshes']==78 and result['hidden_legacy_meshes']==10
 print('CURRENT_ARC_ORIGINAL_NORTH_COUNTS',n,result,flush=True)
 with q.east_arc_history(s):
  n=counts()
  assert (n['original_group_meshes'],n['original_group_visible_meshes'],n['new_arc_meshes'],n['hidden_parent_legacy_meshes'],n['parent_legacy_meshes'],n['east_arc_archive_count'])==(58,58,30,10,10,0)
  print('HISTORICAL_ARC_ORIGINAL_NORTH_COUNTS',n,flush=True)
 print('POST_ARC_COUNTS',counts(),flush=True)
