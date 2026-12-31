"""Check B006 on the official integrated file, optionally save new candidate."""
import bpy,json,sys,gzip
from pathlib import Path
here=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
assert args,'usage: -- PROJECT [new candidate .blend]'
project=Path(args[0]).resolve()
for p in [here,project,project/'lod',project/'lod'/'campus-finish']:sys.path.insert(0,str(p))
sys.path.insert(0,str(here))
from refine_teach5_roof_mast import COL,apply_teach5_roof_mast,check_teach5_roof_mast
from refine_teach5_roof import check_teach5_roof
with gzip.open(project/'lod'/'conference-east'/'scope-layers.json.gz','rt') as f:data=json.load(f)
scene,=[s for s in bpy.data.scenes if any(o.get('档案编号')=='B006' for o in s.objects)]
prior=check_teach5_roof(scene,data)
old=[o for o in scene.objects if COL not in {c.name for c in o.users_collection}]
def sign(o):
    return (tuple(tuple(row) for row in o.matrix_world),o.hide_render,o.hide_viewport,(len(o.data.vertices),len(o.data.polygons)) if o.type=='MESH' else None)
before={o.name:sign(o) for o in old};nscenes=len(bpy.data.scenes)
if not bpy.data.collections.get(COL):apply_teach5_roof_mast(scene,data)
res=check_teach5_roof_mast(scene,data)
assert before=={o.name:sign(o) for o in old} and prior==check_teach5_roof(scene,data) and len(bpy.data.scenes)==nscenes==22
print('B006 MAST PASS '+json.dumps(res,sort_keys=True),flush=True)
if len(args)>1:
    out=Path(args[1]).resolve()
    assert not out.exists() and out!=Path(bpy.data.filepath).resolve()
    bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
