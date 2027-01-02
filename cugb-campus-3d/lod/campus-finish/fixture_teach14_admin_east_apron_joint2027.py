import bpy
from pathlib import Path
s=bpy.context.scene
keys=('B018','B016','政楼','w299166714','w244249227','图书馆','B105','B020','教14','阶梯教室','w1213749876','w299166888','w437731463','w437731464','OSM 校园地表','校区参考边界','S2B_50TMK','分段绿篱','自然分枝树干','校园长椅','树干')
with bpy.data.libraries.load('../official15.blend',link=False) as(src,dst):
 dst.objects=[n for n in src.objects if any(k in n for k in keys)]
 dst.collections=[n for n in src.collections if any(k in n for k in ('B018','B016','政楼','图书馆','B105','B020','教14','阶梯教室'))]
 print('LOAD',len(dst.objects),dst.collections,flush=True)
for c in dst.collections:
 if c and c.name not in s.collection.children:s.collection.children.link(c)
for o in dst.objects:
 if o and o.name not in s.objects:s.collection.objects.link(o)
sat=s.objects.get('S2B_50TMK_20260923_0_L2A')
if sat:
 c=bpy.data.collections.new('隐藏卫星参照夹具');s.collection.children.link(c);c.objects.link(sat)
 for p in list(sat.users_collection):
  if p!=c:p.objects.unlink(sat)
 c.hide_viewport=True;c.hide_render=True
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(Path.cwd()/'joint-fixture.blend'))
