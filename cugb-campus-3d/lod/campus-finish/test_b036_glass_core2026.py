"""Selective real Blender release fixture. CLI -- <prior.blend> <out.blend>."""
import bpy,sys,gzip,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;P=HERE.parent.parent
sys.path[:0]=[str(HERE),str(P),str(P/'lod')]
import refine_b036_glass_core2026 as m
from check_dining_b036 import check as old_check,check_north_west_ribs
from refine_b036_roof_cover import check as roof_check
a=sys.argv[sys.argv.index('--')+1:];assert len(a)==2
src,out=map(lambda x:str(Path(x).resolve()),a)
bpy.ops.wm.read_factory_settings(use_empty=True)
with bpy.data.libraries.load(src,link=False) as (available,selected):
    selected.collections=[x for x in available.collections if x.startswith('11 · B036 餐饮中心') or x=='B036 · 餐饮中心东北双片屋面']
    selected.objects=[x for x in available.objects if x.startswith('B036 · 餐饮中心 · w627109330') or
     x in ('餐饮楼砖红两翼 · 照片参照','餐饮楼弧面玻璃','餐饮楼奶油白楼层带','餐饮楼分樘铝框','餐饮楼浅石竖向柱',m.FLOOR,'OSM 校园地表') or
     x.startswith('错缝花岗岩板 · ') or x.startswith('footway · w1478721513')]
    selected.texts=['B036 字牌替代字形 · SIL OFL'];assert selected.texts[0] in available.texts
s=bpy.context.scene
bpy.data.texts['B036 字牌替代字形 · SIL OFL'].use_fake_user=True
for c in selected.collections:s.collection.children.link(c)
for o in selected.objects:
    if o.name not in s.objects:s.collection.objects.link(o)
bpy.context.view_layer.update()
data=json.load(gzip.open(P/'model/campus-layers.json.gz','rt'))
for row in data['buildings']:row['archive_code']='B036' if row['key']=='w627109330' else ''
# Original source ring is in inverse winding relative to integrated
# clockwise normalized B036 geometry; preserve exact original vertices.
row=next(row for row in data['buildings'] if row['key']=='w627109330')
if tuple(row['polygon'][0][0])==(-100.601,221.474):row['polygon'][0].reverse()
print('OLD BASELINE',old_check(s),roof_check(s),check_north_west_ribs(s,data))
m.apply(s);print('NEW APPLY',m.check(s))
print('OLD APPLY',old_check(s),roof_check(s),check_north_west_ribs(s,data))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=out,compress=True);bpy.ops.wm.open_mainfile(filepath=out)
s=bpy.context.scene
print('NEW REOPEN',m.check(s));print('OLD REOPEN',old_check(s),roof_check(s),check_north_west_ribs(s,data))
