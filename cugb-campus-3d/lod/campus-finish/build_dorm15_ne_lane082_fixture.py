"""Reproduce actual local fixture from verified official release15, not synthetic geometry.
Usage blender -b --python this-file -- official15.blend subset.blend
"""
import bpy,sys,hashlib
from pathlib import Path
f,dest=map(Path,sys.argv[-2:])
h=hashlib.sha256()
with f.open("rb") as stream:
 for data in iter(lambda:stream.read(1<<20),b""):h.update(data)
assert h.hexdigest()=="5b4c9e581eef955a3cc7a785e6095d2de062c0085105476564049c3a55d8f5d4"
with bpy.data.libraries.load(str(f),link=False) as (src,dst):
 keys=("B026","学15","w544569991","中北","支路","地表","地面","底图","卫星","S2B","OSM","校园草","校园范围","校园地")
 keep=[n for n in src.objects if any(k in n for k in keys)];assert len(keep)==527
 dst.objects=keep
s=bpy.context.scene
for o in dst.objects:
 if o and o.name not in s.objects:s.collection.objects.link(o)
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(dest.resolve()),compress=True)
