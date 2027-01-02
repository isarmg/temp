import bpy,sys
srcpath,target=sys.argv[-2:]
with bpy.data.libraries.load(srcpath) as (src,dst):
 dst.collections=[n for n in src.collections if '学17楼' in n or n.startswith('B021 ·') or n.startswith('21 · 学17楼')]
 dst.objects=[n for n in src.objects if n in ('OSM 校园地表','B021 · 学17楼 · w299166889','B021 · 学17楼 · w299166889 · trim','B021 · 学17楼 · w299166889 · 示意门窗')]
for c in dst.collections:
 if c and not c.users:bpy.context.scene.collection.children.link(c)
for o in dst.objects:
 if o and not o.users_collection:bpy.context.scene.collection.objects.link(o)
for o in bpy.data.objects:
 if o.type=='MESH' and not o.users_collection and (o.parent and o.parent.name.startswith('B021 ·')):
  bpy.context.scene.collection.objects.link(o)
for o in bpy.context.scene.objects:
 if '不渲染' in o.name:
  o.hide_set(True)
bpy.context.view_layer.update()
print('COL',len(bpy.context.scene.collection.children),'OBS',len(bpy.context.scene.objects),flush=True)
bpy.ops.wm.save_as_mainfile(filepath=target,compress=True)
