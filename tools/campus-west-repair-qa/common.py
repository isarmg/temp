import os
import sys,bpy,json,gzip,importlib.util
from pathlib import Path
base=Path(__file__).resolve().parents[2]/'cugb-campus-3d'
out=Path(os.environ['CAMPUS_WEST_QA_OUT'])
sys.path[:0]=[str(out),str(base/'lod/campus-finish'),str(base/'lod'),str(base)]
import refine_west_north_blue_courts as blue
import refine_west_north_red_apron as red
import refine_grandstand_west_walk as west
import refine_west_field_outer_apron as outer
import refine_grandstand_south_front_cages as south
import refine_grandstand_north_front_cages as north
import refine_grandstand_center_entry as center
data=json.load(gzip.open(base/'lod/conference-east/scope-layers.json.gz'))
s=bpy.context.scene
def delta(m,func):
 r=json.loads(bpy.data.collections[m]['原实体签名']); c=func(s)
 print('DELTA',m,'original',len(r),'missing',sorted(set(r)-set(c)),'modified',sorted(n for n in set(r)&set(c) if r[n]!=c[n]),'extra',sorted(set(c)-set(r)),flush=True)
 return r,c
def fail(f,label):
 try:f()
 except AssertionError as e:print('EXPECTED FAIL',label,str(e),flush=True)
 else:raise RuntimeError('unexpected pass: '+label)
