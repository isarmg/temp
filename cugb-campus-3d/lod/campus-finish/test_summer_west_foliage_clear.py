"""Actual selective Blender fixture, -- <fourth-batch.blend> <out.blend>."""
import bpy,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;P=HERE.parent.parent
sys.path[:0]=[str(HERE),str(P),str(P/'lod')]
import refine_pergola105 as pergola
from refine_summer_west_roof import check as old_roof, COL as ROOF_COL
from refine_summer_west_foliage_clear import apply,check
from refine_summer_notice106 import check as notice
from refine_westplaza106 import check as west
from refine_frontage105 import check as south
a=sys.argv[sys.argv.index('--')+1:];assert len(a)==2
src,out=map(lambda s:str(Path(s).resolve()),a)
bpy.ops.wm.read_factory_settings(use_empty=True)
archive_names=[pergola.name('西段',p) for p in (pergola.POST,pergola.BRANCH,pergola.TWIG,pergola.LEAF)]+[pergola.name('西段',pergola.LEAF)+f'.00{i}'for i in(1,2,3)]
with bpy.data.libraries.load(src,link=False) as (available,selected):
 selected.collections=[x for x in available.collections if x.startswith(('夏日广场西南','夏日广场南缘','夏日广场精化','夏日广场 · 连续','夏日广场 · 花岗岩','夏日广场西端','学14西侧 · 夏日广场东缘104'))or '105-106' in x]
 selected.objects=[x for x in available.objects if x=='OSM 校园地表' or x.startswith(('residential · w1478721513','residential · w1478721514','错缝花岗岩板 · ','学14西侧104')) or x in ('北面已见门口 · 门槛','夏日广场 · 南侧 · 三级石阶与接步带')]
 selected.meshes=[x for x in archive_names if x in available.meshes];assert len(selected.meshes)==7,selected.meshes
 selected.texts=[x for x in available.texts if x=='西南禁犬牌替代字形 · SIL OFL']
s=bpy.context.scene
for c in selected.collections:
 if c.name not in [x.name for x in s.collection.children_recursive]:s.collection.children.link(c)
for ob in selected.objects:
 if ob.name not in s.objects:s.collection.objects.link(ob)
for m in selected.meshes:m.use_fake_user=True
for t in selected.texts:t.use_fake_user=True
bpy.context.view_layer.update()
def old(s):
 print('OLD ROOF',old_roof(s),flush=True)
 print('OLD PERGOLA',pergola.check(s),flush=True)
 print('OLD NOTICE',notice(s),'OLD WEST',west(s),'OLD SOUTH',south(s),flush=True)
old(s);apply(s);print('NEW APPLY',check(s),flush=True);old(s)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=out,compress=True);bpy.ops.wm.open_mainfile(filepath=out)
s=bpy.context.scene;print('NEW REOPEN',check(s),flush=True);old(s)
