"""B020 northeastern short east return, lower gray-green cladding only."""
import bpy,bmesh,hashlib,json
from mathutils import Vector
from refine_teaching_1 import Front
from refine_lecture_hall import square_tile
from build_east_gate import Batches
COL='B020 · 阶梯教室东北角 | 东返下部实景'
TILE='B020东返 · 近北角连续灰绿方砖'
FOOT='B020东返 · 连续浅冷灰石脚'
LEN=4.45

def frame(s):
 r=next(o for o in s.objects if o.get('档案编号')=='B020'); assert r.get('地图ID')=='w299166888'
 v=[r.matrix_world@x.co for x in r.data.vertices];assert len(v)==8 and abs(v[0].x-236.513)<.005 and abs(v[0].y-255.446)<.005
 f=Front((v[3].x,v[3].y),(v[0].x,v[0].y));assert f.n.x>.999 and 18.48<f.w<18.50
 return r,f

def sig(o):
 h=hashlib.sha256(str((tuple(tuple(a) for a in o.matrix_world),len(o.data.vertices),len(o.data.polygons),o.hide_viewport,o.hide_render)).encode())
 for v in o.data.vertices:h.update(str(tuple(v.co)).encode())
 return h.hexdigest()
def preserved(s):
 r,f=frame(s);return {o.name:sig(o) for o in [r]+list(r.children) if o.type=='MESH' and not o.name.startswith('B020东返')}

def ray(s,f,u,z):
 return s.ray_cast(bpy.context.evaluated_depsgraph_get(),f.p(u,.42,z),-f.n,distance=.45)

def apply(scene):
 r,f=frame(scene);assert not bpy.data.collections.get(COL)
 c=bpy.data.collections.new(COL);scene.collection.children.link(c);c['原建筑']=json.dumps(preserved(scene),ensure_ascii=False,sort_keys=True)
 # Old east face itself remains; only the lower visible 4.45m return gets material volume.
 # Finish thickness is tied to existing north brick construction, not an invented wall.
 g=Batches(c);u=f.w-LEN/2
 f.box(g,TILE,square_tile(f),u,.057,2.02,LEN,.114,3.28)
 foot=scene.objects['北墙 · 浅灰石脚'].data.materials[0]
 f.box(g,FOOT,foot,u,.065,.19,LEN,.130,.38)
 from refine_east_pair import attach
 attach(g,r);c['依据']='校方074/l东北侧低墙实见竖面，075/l仅核相邻北墙方向；墙体上部遮挡，不加窗门；砖缝量级沿原北墙'
 bpy.context.view_layer.update();return check(scene)

def check(scene):
 r,f=frame(scene);c=bpy.data.collections[COL];assert preserved(scene)==json.loads(c['原建筑']);assert set(o.name for o in c.objects)=={TILE,FOOT}
 for o in c.objects:
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges);bm.free();assert o.parent==r
 count=0
 for j in range(20):
  u=f.w-LEN+.13+(LEN-.26)*j/19
  for z in (.14,.30,.65,1.05,1.55,2.15,2.75,3.30):
   h=ray(scene,f,u,z);name=FOOT if z<.38 else TILE;assert h[0] and h[4].name==name,(u,z,h[4].name if h[0] else None);count+=1
 # Preserve physical exposure of the original unknown wall beyond supported region.
 for u in (1.,3.,6.,9.,12.,f.w-LEN-.2):
  for z in (.9,2.,3.2,5.2):
   h=ray(scene,f,u,z);assert h[0] and h[4]==r,(u,z,h[4].name if h[0] else None);count+=1
 for z in (4.0,5.1,6.2):
  h=ray(scene,f,f.w-2.,z);assert h[0] and h[4]==r;count+=1
 # Existing near-north cladding must remain visible (north-facing original ray).
 p0=r.matrix_world@r.data.vertices[0].co;p1=r.matrix_world@r.data.vertices[1].co
 from refine_teaching_1 import Front
 n=Front((p0.x,p0.y),(p1.x,p1.y));d=bpy.context.evaluated_depsgraph_get()
 for i in (.25,.5,.8):
  h=scene.ray_cast(d,n.p(i,.34,.9),-n.n,distance=.35);assert h[0] and h[4].name=='北墙 · 连续灰绿方砖';count+=1
 print('B020 east return',count,'physical probes',len(preserved(scene)),'original objects unchanged');return count
