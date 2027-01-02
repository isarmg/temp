import bpy,os,sys,json,gzip
from pathlib import Path
base=Path(__file__).resolve().parents[2]/'cugb-campus-3d'
out=Path(os.environ['N2_QA_OUT'])
sys.path[:0]=[str(base/'lod/campus-finish'),str(base/'lod'),str(base)]
import refine_ne_n2_red_wall as n2
from refine_ne_west_roof_gable_2027 import apply_ne_west_roof_gable_2027 as apply_n1,check_ne_west_roof_gable_2027 as check_n1
from check_ne_gate_low_rows import check_rendered_ne_rows as check_rows
from check_ne_gate_parcel_strip import check_rendered_ne_parcel as check_parcel
layers=json.load(gzip.open(base/'lod/conference-east/scope-layers.json.gz'))
s=bpy.context.scene
