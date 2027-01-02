import bpy,sys,hashlib
from mathutils import Vector
f, dest=sys.argv[-2:]
h=hashlib.sha256()
with open(f,"rb") as stream:
 for chunk in iter(lambda:stream.read(1<<20),b""):h.update(chunk)
assert h.hexdigest()=="5b4c9e581eef955a3cc7a785e6095d2de062c0085105476564049c3a55d8f5d4"
with bpy.data.libraries.load(f,link=False) as(src,dst):
 print("COLLS", [n for n in src.collections if 'B015' in n or '学10' in n])
 keys=("B015","学10","北面","红砖框格","浅灰腰线","浅灰立筋","地表","原位乔木","自然分枝树干","地面")
 keep=[n for n in src.objects if any(k in n for k in keys)]
 assert len(keep)==627;print("KEEP",len(keep))
 dst.objects=keep
 dst.collections=[n for n in src.collections if n=="B015 · 宿舍公开外立面" or '学10东北首跨114' in n or n.startswith("B015 学10东端113")]
s=bpy.context.scene
for c in dst.collections:
 if c and c.name not in s.collection.children:s.collection.children.link(c)
for o in dst.objects:
 if o and o.name not in s.objects:s.collection.objects.link(o)
bpy.context.view_layer.update()
for n in ["B015 · 宿舍公开外立面", "B015 · 学10东北首跨114 · 实墙楼牌", "B015 学10东端113 · 四层阳台墙"]:
 c=bpy.data.collections.get(n)
 print(n,len(c.all_objects) if c else None)
 if c:
  for o in c.all_objects:
   if o.type=='MESH':print(o.name,len(o.data.vertices),[m.name for m in o.modifiers])
bpy.ops.wm.save_as_mainfile(filepath=dest,compress=True)
