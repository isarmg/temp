import bpy,sys,hashlib
from pathlib import Path
f,dest=map(Path,sys.argv[-2:]);h=hashlib.sha256()
with f.open("rb")as st:
 for b in iter(lambda:st.read(1<<20),b""):h.update(b)
assert h.hexdigest()=="5b4c9e581eef955a3cc7a785e6095d2de062c0085105476564049c3a55d8f5d4"
with bpy.data.libraries.load(str(f),link=False)as(src,dst):
 keys=("B022","B027","B030","学17","自助图书馆","自然分枝树干","树干","原位乔木","地表","草皮","S2B","北马路","夏日广场")
 keep=[n for n in src.objects if any(k in n for k in keys)]
 cols=[n for n in src.collections if n.startswith(("B022","B027"))or "双餐厅" in n or "自助图书馆" in n]
 print("SELECT",len(keep),cols,flush=True);dst.objects=keep;dst.collections=cols
s=bpy.context.scene
for c in dst.collections:
 if c and c.name not in s.collection.children:s.collection.children.link(c)
for o in dst.objects:
 if o and o.name not in s.objects:s.collection.objects.link(o)
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
