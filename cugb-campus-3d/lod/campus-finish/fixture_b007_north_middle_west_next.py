import bpy,sys
srcpath,target=sys.argv[-2:]
with bpy.data.libraries.load(srcpath) as(src,dst):
 dst.collections=[n for n in src.collections if 'B007' in n or 'B008' in n or '教1楼' in n or n=='教学区 · 教1东面与教3东北角']
 dst.objects=[n for n in src.objects if n.startswith('B007 ·') or n.startswith('B008 ·') or n in ('OSM 校园地表','楼牌 · 中文（编辑文字）')]
for c in dst.collections:
 if c and not c.users:bpy.context.scene.collection.children.link(c)
for o in dst.objects:
 if o and not o.users_collection:bpy.context.scene.collection.objects.link(o)
for o in bpy.data.objects:
 if not o.users_collection and o.parent and o.parent.name.startswith(('B007 ·','B008 ·')):
  bpy.context.scene.collection.objects.link(o)
for o in bpy.context.scene.objects:
 if ('不渲染' in o.name or '仅修改器' in o.name) and o.hide_render:o.hide_set(True)
bpy.context.view_layer.update()
print('fixture',len(bpy.context.scene.objects),len(bpy.context.scene.collection.children),flush=True)
bpy.ops.wm.save_as_mainfile(filepath=target,compress=True)
