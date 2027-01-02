import bpy,sys,json
from pathlib import Path
P=Path(__file__).resolve().parent
Q=P.parent/'campus-recover-0102/stage109-111/cugb-campus-3d'
sys.path[:0]=[str(P),str(Q/'lod/campus-finish'),str(Q/'lod'),str(Q)]
from check_b059_north import check_b059_north
from refine_b059_north import GROUP
srcpath=sys.argv[-1]
with bpy.data.libraries.load(srcpath) as (src,dst):
 dst.collections=[n for n in src.collections if n==GROUP or 'B059' in n or '学2楼' in n]
 dst.objects=[n for n in src.objects if n.startswith('B059 ·')]
for c in dst.collections:
 if c and not c.users:bpy.context.scene.collection.children.link(c)
for o in dst.objects:
 if o and not o.users_collection:bpy.context.scene.collection.objects.link(o)
for o in bpy.data.objects:
 if o.type=='MESH' and not o.users_collection and (o.parent and o.parent.name.startswith('B059 ·')):
  bpy.context.scene.collection.objects.link(o)
bpy.context.view_layer.update()
s=bpy.context.scene
other=next(o for o in s.objects if o.get('档案编号')=='B021' and o.type=='MESH')
neighbor=[o for o in (other,*other.children_recursive) if o.type=='MESH' and not o.hide_render and not o.hide_viewport]
unlinked=[o.name for o in neighbor if o.name not in s.objects]
print('raw_neighbor',len(neighbor),'out_of_scene',len(unlinked),json.dumps(unlinked,ensure_ascii=False),flush=True)
print('check_b059_north',json.dumps(check_b059_north(s),ensure_ascii=False),flush=True)
