import bpy,sys
srcpath,target=sys.argv[-2:]
with bpy.data.libraries.load(srcpath) as(src,dst):
 dst.collections=[n for n in src.collections if '东北门东侧' in n or '东北门北排西段' in n or '地大快递驿站' in n or n.startswith('B103')]
 dst.objects=[n for n in src.objects if n.startswith('B103 ·') or n=='OSM 校园地表' or 'w1562475409' in n or 'w627111141' in n]
for c in dst.collections:
 if c and not c.users:bpy.context.scene.collection.children.link(c)
for o in dst.objects:
 if o and not o.users_collection:bpy.context.scene.collection.objects.link(o)
for o in bpy.data.objects:
 if not o.users_collection and o.parent and o.parent.name.startswith('B103 ·'):
  bpy.context.scene.collection.objects.link(o)
bpy.context.view_layer.update()
print('fixture',len(bpy.context.scene.objects),len(bpy.context.scene.collection.children),flush=True)
bpy.ops.wm.save_as_mainfile(filepath=target,compress=True)
