import bpy,sys,gzip,json
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_teach10 import SCOPE, KEY, U, face
def check_teach10(scene,layers):
 f=face(layers); dp=bpy.context.evaluated_depsgraph_get()
 g=bpy.data.collections[SCOPE]
 o,=[x for x in scene.objects if x.get('档案编号')=='B033']
 row,=[b for b in layers['buildings'] if b['key']==KEY]
 vp=[o.matrix_world@v.co for v in o.data.vertices]
 profile=lambda a:{(round(x,3),round(y,3)) for x,y in a}
 assert o.get('地图ID')==KEY and '教10楼' in o.name,(o.name,dict(o.items()))
 assert profile(row['polygon'][0])==profile([v.xy for v in vp]) and len(vp)==12
 assert sorted({round(v.z,3) for v in vp})==[-.027,15.24],sorted({round(v.z,3) for v in vp})
 signs={v.data.body:v for v in g.all_objects if v.type=='FONT'}
 assert signs.keys()=={'马克思主义学院','教10楼'}
 assert all(v.data.font.packed_file and v.dimensions.x>.45 for v in signs.values())
 assert all(v.parent==o and not v.library for v in g.all_objects)
 def ray(u,z,lab):
  p=f.p(u,2.8,z);ok,h,_,_,v,_=scene.ray_cast(dp,p,-f.n,distance=3.025)
  assert ok and v.name.startswith('教10西 · '+lab),(u,z,v.name if v else None)
 for u in (U-.49,U+.49):ray(u,1.55,'双扇暗灰门 · 玻璃')
 for u in (U-1.65,U+1.65):ray(u,1.53,'侧窗 · 可见灰绿玻璃')
 for z in (4.27,7.29,10.47):ray(U-.32,z,'竖列窗 · 灰绿玻璃')
 for u in (15.77,16.87,17.97,19.07):ray(u,2.15,'墙挂矩形牌 · 灰金属无刻字')
 ray(U+3.2,7.7,'红砖立墙')
 p=f.p(U,1.3,1.0);ok,h,_,_,v,_=scene.ray_cast(dp,p,Vector((0,0,-1)),distance=1.1)
 assert ok and v.name.startswith('教10西 · 门前短铺地') and abs(h.z-.037)<.002,(v.name if v else None,h)
 return {'mesh':sum(v.type=='MESH' for v in g.all_objects),'editable_signs':2,'visible_glass_rays':7,'opaque_plaque_rays':4,'wall_blank_rays':1,'apron_rays':1,'original_footprint_points':6}
if __name__=='__main__':
 P=Path(sys.argv[sys.argv.index('--')+1]).resolve()
 sys.path[:0]=[str(Path(__file__).resolve().parent),str(P),str(P/'lod'),str(P/'lod/campus-finish')]
 with gzip.open(P/'lod/conference-east/scope-layers.json.gz','rt') as f:layers=json.load(f)
 print('TEACH10_QA',json.dumps(check_teach10(bpy.context.scene,layers),ensure_ascii=False))
