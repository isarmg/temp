"""Standalone test on latest released integrated Blender, no full build."""
import bpy,sys,json,os
from pathlib import Path
src=Path(os.environ.get("CUGB_CAMPUS_SOURCE",str(Path(__file__).resolve().parent))).resolve()
sys.path[:0]=[str(src),str(src.parent),str(src.parent.parent)]
sys.path.insert(0,str(Path(__file__).resolve().parent))
import refine_summer_stone_platform as m
from refine_plaza_surface import check as old_floor
from refine_summer_conifers import check as old_trees
from refine_northstairs098 import check as old_stairs
from refine_northbeds098 import check as old_beds
from refine_westplaza106 import check as old_west
scene=next(s for s in bpy.data.scenes if m.FLOOR in s.objects)
assert len(bpy.data.scenes)==22
before=len(scene.objects)
m.apply(scene)
assert len(scene.objects)==before+1
print("NEW",json.dumps(m.check(scene),ensure_ascii=False),flush=True)
print("OLD FLOOR",old_floor(scene),flush=True)
print("OLD TREES",old_trees(scene),flush=True)
print("OLD STAIRS",old_stairs(scene),flush=True)
print("OLD BEDS",old_beds(scene),flush=True)
print("OLD WEST",old_west(scene),flush=True)
# Save/reopen only if requested by coordinator; no second copy of giant file.
print("PASS SUMMER STONE PLATFORM",len(bpy.data.scenes),len(scene.objects),flush=True)
