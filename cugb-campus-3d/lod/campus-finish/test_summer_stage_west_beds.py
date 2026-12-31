import bpy,sys,os
from pathlib import Path
p=Path(__file__).resolve().parent
s=Path(os.environ["CUGB_CAMPUS_SOURCE"])
sys.path[:0]=[str(p),str(s),str(s.parent),str(s.parent.parent)]
import refine_summer_stage_west_beds as m
from refine_summer_stone_platform import check as stage
from refine_plaza_surface import check as floor
from refine_northstairs098 import check as stair
from refine_northbeds098 import check as beds
from refine_westplaza106 import check as west
scene=next(sc for sc in bpy.data.scenes if m.FLOOR in sc.objects)
count=len(scene.objects)
assert len(bpy.data.scenes)==22
m.apply(scene);assert len(scene.objects)==count+8
print("NEW",m.check(scene),flush=True)
print("OLD STAGE",stage(scene),flush=True)
print("OLD FLOOR",floor(scene),flush=True)
print("OLD STAIR",stair(scene),flush=True)
print("OLD NE BEDS",beds(scene),flush=True)
print("OLD WEST",west(scene),flush=True)
print("PASS",len(bpy.data.scenes),len(scene.objects),flush=True)
