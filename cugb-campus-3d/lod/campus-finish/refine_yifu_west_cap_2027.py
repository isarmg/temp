"""B017: photo-registered 12 upper west cap windows; preserve west core and source."""
import bpy,bmesh
from mathutils import Vector
from refine_yifu import frame,LONG_D,ROOF,LINTEL
from refine_testing_nw_2027 import Face,panel,window_mesh
COL='B017 · 逸夫楼 | 西端灰檐实见四轴'
MARK='B017西端灰檐实证'
S0,S1=7.10,LONG_D-.045;Z0,Z1=LINTEL+.24,ROOF-.012
SCALE=.45
AXES=((8.32,.96),(11.40,1.06),(14.54,1.06),(17.65,.95))
WW=tuple((u,w,32.46+3.84*i,2.74) for i in range(3) for u,w in AXES)
SOURCE='校方021/f、023/u原全景同位；2026年10月29–30日秋运会原片01142846oc0j.jpg西端上灰檐四轴三排直接可辨。'
MATS={'wall':'逸夫楼 · 上带浅灰板1','sill':'逸夫楼 · 阳极铝','dark':'逸夫楼 · 结构阴影','glass':'逸夫楼 · 深窗玻璃 1','glass2':'逸夫楼 · 深窗玻璃 2','frame':'逸夫楼 · 钛灰窗套'}
class ScaledFace:
 def __init__(self,f):self.f=f;self.n=f.n;self.w=f.w
 def p(self,s,d,z):return self.f.p(s,d*SCALE,z)
 def loc(self,p):
  s,d,z=self.f.loc(p);return s,d/SCALE,z
def ref(scene,layers):
 root,=[o for o in scene.objects if o.get('档案编号')=='B017']
 assert root.get('地图ID')=='w244249228' and root.get('两处南门')
 c,u,v=frame(layers);a=c-u*.15;b=a+v*LONG_D
 f=Face(a.xy,b.xy)
 assert f.n.dot(-u)>.9999 and abs(f.w-LONG_D)<.001
 return root,ScaledFace(f)
def finish(mesh,name,group,root,mats,kind):
 anchor=sum(mesh.v,Vector())/len(mesh.v)
 m=bpy.data.meshes.new(name);m.from_pydata([v-anchor for v in mesh.v],[],mesh.faces);m.update()
 k=list(dict.fromkeys(mesh.ids))
 for key in k:m.materials.append(mats[key])
 for p,key in zip(m.polygons,mesh.ids):p.material_index=k.index(key)
 o=bpy.data.objects.new(name,m);group.objects.link(o);o.parent=root;o.matrix_parent_inverse=root.matrix_world.inverted();o.location=anchor
 o[MARK]=True;o['类别']=kind;return o
def prev_support(scene,root,f,dg,active=False):
 n=0
 for s in (S0+.05,(S0+S1)/2,S1-.05):
  for z in (Z0+.10,(Z0+Z1)/2,Z1-.10):
   start=f.p(s,-.025 if active else .85,z)
   ok,p,_,_,o,_=scene.ray_cast(dg,start,-f.n,distance=1.4)
   assert ok and o.parent==root and not o.get(MARK),(s,z,o.name if ok else None)
   n+=1
 return n
def apply_yifu_west_cap_2027(scene,layers):
 if bpy.data.collections.get(COL):return check_yifu_west_cap_2027(scene,layers)
 root,f=ref(scene,layers);dg=bpy.context.evaluated_depsgraph_get();prev_support(scene,root,f,dg)
 mats={k:bpy.data.materials.get(v) for k,v in MATS.items()};assert all(mats.values())
 group=bpy.data.collections.new(COL);root.users_collection[0].children.link(group);group['照片']=SOURCE
 group['范围']='只西端突高浅石芯以南灰檐三排12实见窗轴；不改芯墙、屋顶、暗腰层、下墙、南门、东端。旧底版覆盖而非删除。'
 finish(panel(f,S0,S1,Z0,Z1,WW),'逸夫西檐 · 实景灰板凹口',group,root,mats,'墙')
 for i,(u,w,z,h) in enumerate(WW,1):
  finish(window_mesh(f,u,w,z,h),'逸夫西檐 · 实见窗%02d'%i,group,root,mats,'窗')
 bpy.context.view_layer.update()
 return check_yifu_west_cap_2027(scene,layers)
def check_yifu_west_cap_2027(scene,layers):
 root,f=ref(scene,layers);group=bpy.data.collections[COL];assert len(group.objects)==13
 for o in group.objects:
  assert o.type=='MESH' and o.parent==root and o[MARK] and not o.hide_render
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0;bm.free()
  for p in o.data.vertices:
   s,d,z=f.loc(o.matrix_world@p.co);assert S0-.001<=s<=S1+.001 and -.015<=d<=.296 and Z0-.001<=z<=Z1+.001
 dg=bpy.context.evaluated_depsgraph_get();n=0;solid=0
 def hit(s,z,kind,mat,d):
  ok,p,_,poly,o,_=scene.ray_cast(dg,f.p(s,.55,z),-f.n,distance=.60)
  assert ok and o in group.objects.values() and o['类别']==kind and o.data.materials[o.data.polygons[poly].material_index].name==MATS[mat],(s,z,kind,o.name if ok else None)
  assert abs(f.loc(p)[1]-d)<.003,(s,z,f.loc(p)[1],d)
 for u,w,z,h in WW:
  for d,mat,depth in ((-w*.24,'glass',.126),(w*.24,'glass2',.126),(0,'frame',.189)):
   hit(u+d,z+h*.49,'窗',mat,depth);n+=1
  hit(u-w/2-.045,z+h*.49,'墙','wall',.215);solid+=1
 # Below panel and within high core must remain original first hit.
 other=0
 for s,z in ((4.5,40.),(4.5,35.),(10.,29.),(17.,25.)):
  ok,p,_,_,o,_=scene.ray_cast(dg,f.p(s,1.10,z),-f.n,distance=3.5)
  assert ok and o.parent==root and not o.get(MARK),(s,z,o.name if ok else None);other+=1
 return {'observed_west_cap_windows':12,'closed_editable_meshes':13,'native_glass_frame_probes':n,'native_wall_probes':solid,'old_support_probes':prev_support(scene,root,f,dg,True),'untouched_core_lower_control_probes':other}
