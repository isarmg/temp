import bpy,sys
srcpath,target=sys.argv[-2:]
with bpy.data.libraries.load(srcpath) as(src,dst):
 dst.collections=[n for n in src.collections if '中北路南口 · 黄白导向标线'==n or n.startswith('B028') or '学16' in n]
 dst.objects=[n for n in src.objects if n=='OSM 校园地表' or n=='中北路' or n.startswith('摇篮路口 · 过街落坡') or n.startswith('B028 ·') or n.startswith('学16东南停车')]
for c in dst.collections:
 if c and not c.users:bpy.context.scene.collection.children.link(c)
for o in dst.objects:
 if o and not o.users_collection:bpy.context.scene.collection.objects.link(o)
for o in bpy.data.objects:
 if o.type=='MESH' and not o.users_collection and o.parent and o.parent.name.startswith('B028 ·'):
  bpy.context.scene.collection.objects.link(o)
for o in bpy.context.scene.objects:
 if '不渲染' in o.name:o.hide_set(True)
bpy.context.view_layer.update()
print('objects',len(bpy.context.scene.objects),'collections',len(bpy.context.scene.collection.children),flush=True)
bpy.ops.wm.save_as_mainfile(filepath=target,compress=True)
