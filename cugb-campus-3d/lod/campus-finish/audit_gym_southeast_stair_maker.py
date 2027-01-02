import bpy,sys
from mathutils import Vector
sys.path.insert(0,sys.argv[-1])
import refine_gym_southeast_stair_maker as r
s=bpy.context.scene;g=bpy.data.collections[r.GROUP];root,*_=r.frame(s)
def bounds(o):
 p=[o.matrix_world@Vector(v)for v in o.bound_box];return [(min(x[i]for x in p),max(x[i]for x in p))for i in range(3)]
def near(a,b):return all(x[0]<=y[1]+.001 and y[0]<=x[1]+.001 for x,y in zip(a,b))
bs={}
for a in g.objects:
 t=r.bvh(a);b=bounds(a);hits=[];n=0
 for o in s.objects:
  if o.type!='MESH' or o.hide_render or o.hide_viewport or o.get(r.TAG) or not near(b,bounds(o)):continue
  if o.name not in bs:bs[o.name]=r.bvh(o,True)
  h=t.overlap(bs[o.name]);n+=1
  if h:hits.append((o.name,len(h)))
 print(a.name,n,hits,flush=True)
 expected={'入口近端石坪':{'OSM 校园地表'},'三道宽灰石阶':{'OSM 校园地表'},'彩阶主体':{'OSM 校园地表'},'上部平台':{'OSM 校园地表'},'平台内侧连接条':{root.name},'平台内侧暗面':{root.name,'B005 · 山墙水平分板'},'上端浅灰回墙面':set(),'回墙分板':set(),'可见彩色立面':set(),'双侧不锈钢扶手':set(),'密排金属竖杆':set()}
 label=a.name[len(r.PREFIX):]
 assert all(k in expected[label] for k,v in hits),(label,hits)
print('PASS only established ground/support contacts, no unrelated collision',flush=True)
