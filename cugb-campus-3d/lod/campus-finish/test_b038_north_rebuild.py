import bpy,gzip,json,sys,hashlib,os
from pathlib import Path
P=Path(__file__).resolve().parent
S=Path(os.environ.get("CUGB_CAMPUS_SOURCE",str(P)))
sys.path[:0]=[str(P),str(S),str(S.parent),str(S.parent.parent)]
from refine_b038_north_rebuild import *
from check_b038_south import check_b038_south
from refine_b038_east import check_b038_east
from refine_b038_west_corner import check_b038_west_corner
from refine_b038_roof import check_b038_roof
L=json.load(gzip.open(S.parent/'conference-east/scope-layers.json.gz','rt'))
s=next(sc for sc in bpy.data.scenes if any(o.get('档案编号')=='B038' for o in sc.objects))
bpy.context.window.scene=s
bpy.context.view_layer.update()
from refine_b038_height import rootof,MARK as HEIGHT_MARK,current_check
if rootof(s).get(HEIGHT_MARK):
 print("B038_CURRENT_REOPEN_PASS",json.dumps(current_check(s,L),ensure_ascii=False),flush=True)
 raise SystemExit(0)
def untouched():
 return {"south":check_b038_south(s,L),"east":check_b038_east(s,L),"west":check_b038_west_corner(s,L),"roof":check_b038_roof(s,L)}
if COL not in bpy.data.collections:
 before={o.name:sig(o) for o in s.objects if o.type=='MESH'}
 state={o.name:(o.hide_render,o.hide_viewport,o.hide_get()) for o in s.objects}
 oldbefore=untouched();print("UNCHANGED OLD BEFORE",oldbefore,flush=True)
 hist={"historical_mid":check_b038_north_street(s,L),"historical_west_belt":check_b038_northwest_belt(s,L),"historical_east_red":check_b038_northeast_red(s,L)};print("HISTORICAL BEFORE",hist,flush=True)
 result=apply_b038_north_rebuild(s,s.collection,L);print('APPLY',result,flush=True)
 assert all(sig(s.objects[n])==h for n,h in before.items())
 arch=json.loads(bpy.data.collections[COL]["原可逆归档"])
 assert all((s.objects[n].hide_render,s.objects[n].hide_viewport,s.objects[n].hide_get())==v for n,v in state.items() if n not in arch)
 assert untouched()==oldbefore
 result=check_b038_north_rebuild(s,L)
 assert result['historical_rollback_checks']==hist
 print("ALL ORIGINAL MESH SIGNATURES",len(before),"intended hidden archives",len(arch),flush=True)
 bpy.ops.wm.save_as_mainfile(filepath=str(P/'b038-north-rebuilt-tested.blend'))
else:
 result=check_b038_north_rebuild(s,L);print("UNCHANGED OLD REOPEN",untouched(),flush=True)
print("RESULT",json.dumps(result,ensure_ascii=False),flush=True)
