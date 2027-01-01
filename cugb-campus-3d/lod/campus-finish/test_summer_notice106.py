"""Selective real Blender test; -- <actual prior.blend> <out.blend>."""
import sys,bpy
from pathlib import Path
HERE=Path(__file__).resolve().parent;P=HERE.parent.parent
sys.path[:0]=[str(HERE),str(P),str(P/'lod')]
from refine_summer_notice106 import apply,check
from refine_westplaza106 import check as west_check
from refine_frontage105 import check as south_check
a=sys.argv[sys.argv.index('--')+1:];assert len(a)==2
src,out=map(lambda s:str(Path(s).resolve()),a)
bpy.ops.wm.read_factory_settings(use_empty=True)
with bpy.data.libraries.load(src,link=False) as (available,selected):
 selected.collections=[x for x in available.collections if x.startswith(('夏日广场西南','夏日广场南缘','夏日广场精化','夏日广场 · 连续','夏日广场 · 花岗岩','夏日广场西端','学14西侧 · 夏日广场东缘104')) or '105-106' in x]
 selected.objects=[x for x in available.objects if x=='OSM 校园地表' or x.startswith(('residential · w1478721513','residential · w1478721514','错缝花岗岩板 · ','学14西侧104')) or x in ('北面已见门口 · 门槛','夏日广场 · 南侧 · 三级石阶与接步带')]
s=bpy.context.scene
for c in selected.collections:
 if c.name not in [x.name for x in s.collection.children_recursive]:s.collection.children.link(c)
for ob in selected.objects:
 if ob.name not in s.objects:s.collection.objects.link(ob)
bpy.context.view_layer.update()
print('OLD BEFORE',west_check(s),south_check(s),flush=True)
apply(s);print('NEW APPLY',check(s),'OLD AFTER',west_check(s),south_check(s),flush=True)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=out,compress=True)
bpy.ops.wm.open_mainfile(filepath=out);s=bpy.context.scene
print('NEW REOPEN',check(s),'OLD REOPEN',west_check(s),south_check(s),flush=True)
