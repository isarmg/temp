"""Blender cold-read test: apply to selected true official15 neighbours, save, then check only."""
import sys,bpy,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'campus-recover-0102/stage94-96/cugb-campus-3d/lod/campus-finish'))
from refine_dorm15_east_lamps083 import apply,check
args=sys.argv[sys.argv.index('--')+1:]
if args[0]=='apply':
 print('apply',json.dumps(apply(bpy.context.scene),ensure_ascii=False),flush=True)
 bpy.ops.wm.save_as_mainfile(filepath=str(Path(args[1]).resolve()),compress=True)
elif args[0]=='check':
 print('coldcheck',json.dumps(check(bpy.context.scene),ensure_ascii=False),flush=True)
else:raise RuntimeError(args)
