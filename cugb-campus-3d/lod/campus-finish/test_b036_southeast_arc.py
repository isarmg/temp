"""CLI: blender -b --python test_b036_southeast_arc.py -- <2nd-batch blend> <out.blend>."""
import bpy,sys,json,gzip
from pathlib import Path
HERE=Path(__file__).resolve().parent;P=HERE.parent.parent
sys.path[:0]=[str(HERE),str(P),str(P/'lod')]
import refine_b036_southeast_arc as m
from check_dining_b036 import check as old_check,check_north_west_ribs
from refine_b036_glass_core2026 import check as core_check
from refine_b036_roof_cover import check as roof_check
from refine_dining_south_highface import check as south_check
from refine_dining_southeast_lamps import check as lamps_check
a=sys.argv[sys.argv.index('--')+1:];assert len(a)==2
src,out=map(lambda x:str(Path(x).resolve()),a)
bpy.ops.wm.read_factory_settings(use_empty=True)
with bpy.data.libraries.load(src,link=False) as (available,selected):
    selected.collections=[x for x in available.collections if 'B036' in x or x.startswith('夏日广场西南') or x.startswith('夏日广场南缘') or x.startswith('餐饮中心东南弧廊 · 两座四球庭院灯')]
    selected.objects=[x for x in available.objects if x.startswith('B036 · 餐饮中心 · w627109330') or
     x in ('餐饮楼砖红两翼 · 照片参照','餐饮楼弧面玻璃','餐饮楼奶油白楼层带','餐饮楼分樘铝框','餐饮楼浅石竖向柱',m.FLOOR,'OSM 校园地表') or
     x.startswith(('错缝花岗岩板 · ','footway · ','service · ','residential · ','pedestrian · ','path · '))]
    selected.texts=[x for x in available.texts if 'B036 字牌' in x]
s=bpy.context.scene
for t in selected.texts:t.use_fake_user=True
for c in selected.collections:
    if c.name not in [x.name for x in s.collection.children_recursive]:s.collection.children.link(c)
for o in selected.objects:
    if o.name not in s.objects:s.collection.objects.link(o)
bpy.context.view_layer.update()
data=json.load(gzip.open(P/'model/campus-layers.json.gz','rt'))
for row in data['buildings']:row['archive_code']='B036' if row['key']=='w627109330' else ''
row=next(row for row in data['buildings'] if row['key']=='w627109330')
if tuple(row['polygon'][0][0])==(-100.601,221.474):row['polygon'][0].reverse()
def checks(s):
    print('BASE Arc',old_check(s),'BASE Central',core_check(s),'BASE Roof',roof_check(s),'BASE North ribs',check_north_west_ribs(s,data),'BASE South sign',south_check(s),'BASE Lamps',lamps_check(s),flush=True)
checks(s);m.apply(s);print('NEW APPLY',m.check(s),flush=True);checks(s)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=out,compress=True);bpy.ops.wm.open_mainfile(filepath=out)
s=bpy.context.scene;print('NEW REOPEN',m.check(s),flush=True);checks(s)
