import bpy,sys,gzip,json,os
from pathlib import Path
p=Path('campus-recover-0102/stage118-119/cugb-campus-3d').resolve()
sys.path[:0]=[str(Path(__file__).resolve().parent),str(p/'lod/campus-finish'),str(p/'lod'),str(p)]
import refine_east_basket_north_planter_2027 as n
from refine_east_north_basketball import check_east_north_basketball
from refine_east_basket_east_seats_2027 import apply_east_basket_east_seats_2027,check_east_basket_east_seats_2027
from refine_east_basket_north_seats_2027 import build as north_apply,check as north_check
from refine_jinshiping_east import check_jinshiping_east
from check_jinshiping_exhibits import verify
from check_yaolan_east_road import check_yaolan_east_road
from check_dining_north_access import scan
l=json.load(gzip.open(p/'lod/conference-east/scope-layers.json.gz','rt'));s=bpy.context.scene
mode=sys.argv[-1];bpy.context.view_layer.update()
def old():
 a=check_east_north_basketball(s,l);b=check_east_basket_east_seats_2027(s,l);c=north_check(s,l);d=check_jinshiping_east(s);verify();e=check_yaolan_east_road(s,l)
 return dict(courts=a,east_seats=b,north_seats=c,jinshi=d,road=e)
if mode=='apply':
 apply_east_basket_east_seats_2027(s,l);north_apply(s,l);bpy.context.view_layer.update()
 before=old();print('PRIOR',before,flush=True);sig=json.dumps(scan(s),sort_keys=True);s['NORTH_PLANTER_PRE']=sig;s['NORTH_PLANTER_PRE_CHECK']=json.dumps(before,sort_keys=True)
 print('NEW',n.apply(s),flush=True)
 assert json.dumps(scan(s,tuple(o.name for o in s.collection.children[n.COL].objects)),sort_keys=True)==sig
 assert old()==before
 bpy.ops.wm.save_as_mainfile(filepath=str(Path('east-strip-0102/candidate.blend').resolve()),compress=True)
else:
 assert json.dumps(scan(s,tuple(o.name for o in s.collection.children[n.COL].objects)),sort_keys=True)==s['NORTH_PLANTER_PRE']
 assert json.dumps(old(),sort_keys=True)==s['NORTH_PLANTER_PRE_CHECK']
 print('COLD',n.check(s),flush=True)
 print('ALL OLD SIGNATURES',len(json.loads(s['NORTH_PLANTER_PRE'])[0]),flush=True)
