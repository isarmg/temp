"""Actual released file selective fixture; CLI -- <release.blend> <out.blend>."""
import bpy,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import refine_summer_name_sign as m
a=sys.argv[sys.argv.index('--')+1:]
assert len(a)==2
src,out=map(lambda x:str(Path(x).resolve()),a)
bpy.ops.wm.read_factory_settings(use_empty=True)
names=[m.FLOOR,'方树池石边','方形树池土面','乔木的树干与主枝','OSM 校园地表']
with bpy.data.libraries.load(src,link=False) as (available,selected):
    assert all(n in available.objects for n in names);selected.objects=list(names)
s=bpy.context.scene
for o in selected.objects:s.collection.objects.link(o)
bpy.context.view_layer.update()
for x in (-43.7,-43.55,-43.4,-43.25,-43.1,-42.95,-42.8,-42.6,-42.3):
    for y in (208.1,208.4,208.7,209,209.3):
        n,z=m.ray(s,x,y);assert n==m.FLOOR and abs(z-.46)<.00015
m.apply(s);print('APPLY PASS',m.check(s))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=out,compress=True)
bpy.ops.wm.open_mainfile(filepath=out)
print('REOPEN PASS',m.check(bpy.context.scene))
