"""Actual official15 local fixture for retained Leiyuan flowerbed."""
import bpy,sys,hashlib
from pathlib import Path
f,dest=map(Path,sys.argv[-2:])
h=hashlib.sha256()
with f.open("rb") as stream:
 for data in iter(lambda:stream.read(1<<20),b""):h.update(data)
assert h.hexdigest()=="5b4c9e581eef955a3cc7a785e6095d2de062c0085105476564049c3a55d8f5d4"
with bpy.data.libraries.load(str(f),link=False) as (src,dst):
 keys=("磊园","学16","B028","w437731457","自然分枝树干","地表","草皮","S2B","公园","乔木","灌木","树干","绿篱","体育馆")
 keep=[n for n in src.objects if any(k in n for k in keys)]
 assert len(keep)==807;dst.objects=keep
s=bpy.context.scene
for o in dst.objects:
 if o and o.name not in s.objects:s.collection.objects.link(o)
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(dest.resolve()),compress=True)
