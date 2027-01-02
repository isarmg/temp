import bpy,sys,json,gzip
from pathlib import Path
p=Path('campus-recover-0102/stage115-117/cugb-campus-3d/lod/campus-finish').resolve()
sys.path[:0]=[str(Path('southwest-next7').resolve()),str(p),str(p.parent),str(p.parent.parent)]
import refine_b019_ne_hedge2027 as a
import teach12_north_reveals as n,teach12_east_reveals as e,refine_teach12_frontage as f,refine_teach12_roof_fields as r,refine_teach12_west_alley074 as w
from check_teach12_sign import check_teach12_sign
from refine_b023_north_east_grass_2027 import signature
data=json.load(gzip.open(p.parent/'conference-east/scope-layers.json.gz','rt'));s=bpy.context.scene
def sig():return {v.name:signature(v)for v in s.objects if v.type=='MESH' and not v.name.startswith(a.P)}
def prev():
 return {'north':n.check(s,data),'east':e.check(s,data),'sign':check_teach12_sign(s,data),'frontage':f.check(s),'roof':r.check(s),'west_walk':w.check(s)}
if a.COL not in bpy.data.collections:
 if n.COL not in bpy.data.collections:n.apply(s,data)
 if e.COL not in bpy.data.collections:e.apply(s,data)
 if w.COL not in bpy.data.collections:w.apply(s)
 old=prev();ss=sig();res=a.apply(s);assert sig()==ss and prev()==old
 s['B019 east hedge fixture signatures']=json.dumps(ss,sort_keys=True)
 s['B019 east hedge fixture history']=json.dumps(old,sort_keys=True,ensure_ascii=False)
 print('APPLY',res,'OLD',old,'all old meshes',len(ss),flush=True)
 bpy.ops.wm.save_as_mainfile(filepath=str(Path('southwest-next7/candidate.blend').resolve()),compress=True,relative_remap=False)
else:
 assert sig()==json.loads(s['B019 east hedge fixture signatures']);old=prev();assert json.dumps(old,sort_keys=True,ensure_ascii=False)==s['B019 east hedge fixture history']
 print('COLD',a.check(s),'OLD',old,'all old meshes',len(sig()),flush=True)
