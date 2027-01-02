import bpy,sys,hashlib
from pathlib import Path
from mathutils import Vector
f,dest=map(Path,sys.argv[-2:])
assert hashlib.file_digest(f.open('rb'),'sha256').hexdigest()=='5b4c9e581eef955a3cc7a785e6095d2de062c0085105476564049c3a55d8f5d4'
bpy.ops.wm.read_factory_settings(use_empty=True)
with bpy.data.libraries.load(str(f),link=False) as (src,dst):
 keys=('B026','学15','中北','地表','地面','底图','卫星','S2B','OSM','树','草','灯','步道','绿篱','灌木','路缘')
 keep=[n for n in src.objects if any(k in n for k in keys)]
 print('selected',len(keep),flush=True);dst.objects=keep
s=bpy.context.scene
for o in dst.objects:
 if o and o.name not in s.objects:s.collection.objects.link(o)
bpy.context.view_layer.update()
assert '西侧 · 树下疏草' in s.objects
bpy.ops.wm.save_as_mainfile(filepath=str(dest.resolve()),compress=True)
