import bpy
from pathlib import Path
from mathutils import Vector
p=Path('campus-ci-repair-0102/official15.blend').resolve()
with bpy.data.libraries.load(str(p),link=False) as(src,dst):
 dst.collections=[n for n in src.collections if any(k in n for k in ('B019','教12','B020','阶梯教室','求真路','科研楼','路侧树','校园乔木'))]
 dst.texts=[n for n in src.texts if "教12" in n]
 dst.objects=[n for n in src.objects if any(k in n for k in ('B019','B020','教12','阶梯教室','OSM 校园地表','residential ·','service ·','footway ·','科研楼','树干','绿篱'))]
for c in dst.collections:
 if c and c.name not in bpy.context.scene.collection.children and not any(c.name in k.children for k in dst.collections):bpy.context.scene.collection.children.link(c)
for o in dst.objects:
 if o and o.name not in bpy.context.scene.objects:bpy.context.scene.collection.objects.link(o)
bpy.context.view_layer.update()
s=bpy.context.scene
for o in s.objects:
 if o.type!='MESH':continue
 v=[o.matrix_world@Vector(p)for p in o.bound_box]
 a=[min(q[i]for q in v)for i in range(3)];b=[max(q[i]for q in v)for i in range(3)]
 if a[0]<290 and b[0]>274 and a[1]<269 and b[1]>236 and a[2]<.5:print(o.name,a,b)
print('FIX',len(s.objects))
for tx in dst.texts:
 if tx:tx.use_fake_user=True
for font in bpy.data.fonts:
 if font.packed_file and "Teach12PlacardSans.otf" in font.filepath:font.filepath="//Teach12PlacardSans.otf"
bpy.ops.wm.save_as_mainfile(filepath=str(Path('southwest-next7/fixture.blend').resolve()),compress=True,relative_remap=False)
