"""B025 south long wing: seven visible paired window axes, five upper rows.
Historic 2016 visual evidence for durable masonry only; preserve unverified ends,
service equipment, ground floor, prior detailed walls and roof.
"""
import bpy,bmesh
from mathutils import Vector
from refine_testing_nw_2027 import Face,Mesh,panel,window_mesh,frames,MATS,MARK as OLD_MARK
COL='B025 · 测试楼南长墙历史实景配对上窗'
MARK='B025南长墙历史可辨上窗'
PREFIX='测试楼南翼 · '
U=(3.8,6.4,10.7,13.3,17.6,20.2,24.6,27.2,31.5,34.1,38.5,41.1,45.4,48.0)
R=((4.20,1.62,1.92),(7.46,1.62,1.92),(10.72,1.62,1.92),(13.98,1.54,1.86),(17.24,1.25,1.76))
WW=tuple((u,w,z,h)for z,h,w in R for u in U)
START,END=.08,50.05
Z0,Z1=3.05,19.08

def reference(scene,layers):
 root,_=frames(scene,layers);r=next(a for a in layers['buildings']if a['archive_code']=='B025');q=r['polygon'][0];f=Face(q[4],q[3]);assert 61.72<f.w<61.75 and f.n.y<-.999
 return root,scene.objects['B025 · 教11楼 · w338591561 · 示意门窗'],f

def own(m,name,c,r,mats):
 o=m.finish(name,c,r,mats,'持久外观','south_long');o.name=PREFIX+name;o.data.name=o.name
 if OLD_MARK in o:del o[OLD_MARK]
 o[MARK]=True
 return o

def window(f,u,w,z,h):
 m=window_mesh(f,u,w,z,h)
 # Only durable visible aluminum transom; no unverified 2016 grilles/AC.
 b=u+w/2-.041;a=u-w/2+.041;fw=.045
 for l,r in ((a+fw,u-fw/2),(u+fw/2,b-fw)):
  m.box(f,l,r,.143,.189,z+.73*h-.022,z+.73*h+.022,'frame')
 return m

def apply_testing_south_upper_2027(scene,layers):
 root,old,f=reference(scene,layers);assert not bpy.data.collections.get(COL)
 mats={k:bpy.data.materials.get(v)for k,v in MATS.items()};assert all(mats.values());dg=bpy.context.evaluated_depsgraph_get();hits=0
 for u in (1.,6.,12.,20.,28.,36.,44.,49.):
  for z in (4.,5.3,8.,11.,14.,18.):
   hit,p,n,i,o,_=scene.ray_cast(dg,f.p(u,.8,z),-f.n,distance=.9)
   assert hit and o in (root,old),(u,z,o and o.name);hits+=o==old
 assert hits>0
 c=bpy.data.collections.new(COL);root.users_collection[0].children.link(c)
 c['证据']='2016-01-11独立冬季街景330/350/370/390/410高仰角，2026现行与两历史正射确认原L体量；2016-12通风改造仅设备另证，近年南墙未有无遮挡照片。'
 c['边界']='只复原南长翼明确可辨7对轴、五上排耐久窗洞/腰带；首层、东末约11.7m和设备/格网不外推。保留全部旧几何与材质。'
 c['旧示意命中']=hits
 own(panel(f,START,END,Z0,Z1,WW),'浅米连续配对上窗墙皮',c,root,mats)
 for i,(u,w,z,h)in enumerate(WW,1):own(window(f,u,w,z,h),f'配对上窗{i:02d}',c,root,mats)
 # Two continuous parallel terra-cotta lines below each documented upper sill;
 # crop to observed window section, not the unknown east end.
 for i,(z,h,w)in enumerate(R,1):
  m=Mesh()
  m.box(f,START,END,.215,.263,z-.42,z-.28,'brown')
  m.box(f,START,END,.215,.263,z-.91,z-.77,'brown')
  own(m,f'赭棕双层腰线{i:02d}',c,root,mats)
 # The full southern roof-edge projection is visible across both endpoint views.
 # Thin overhang matches known 2025 north/west roof-eave levels.
 m=Mesh();m.box(f,.05,f.w-.05,-.014,.38,19.09,19.33,'brown');m.box(f,.05,f.w-.05,-.014,.48,19.33,19.53,'sill');own(m,'全段连续棕檐与浅灰滴水',c,root,mats)
 scene.view_layers[0].update();return check_testing_south_upper_2027(scene,layers)

def check_testing_south_upper_2027(scene,layers):
 root,old,f=reference(scene,layers);c=bpy.data.collections[COL];obs=list(c.objects)
 assert len(obs)==77 and all(o.parent==root and o.type=='MESH' and o.get(MARK)for o in obs)
 for o in obs:
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges)and bm.calc_volume(signed=True)>0,o.name;bm.free()
 dg=bpy.context.evaluated_depsgraph_get();gl=fr=sl=wa=ba=ea=out=0
 def cast(u,z,expected):
  h,p,n,i,o,_=scene.ray_cast(dg,f.p(u,.80,z),-f.n,distance=.9)
  assert h and o.get(MARK),(u,z,o and o.name)
  assert o.data.materials[o.data.polygons[i].material_index].name in [MATS[k] for k in expected],(u,z,o.name,i)
  return 1
 for u,w,z,h in WW:
  for du in (-.22*w,.22*w):
   for dz in (.26*h,.58*h):gl+=cast(u+du,z+dz,('glass','glass2'))
  fr+=cast(u,z+.45*h,('frame',));sl+=cast(u,z-.036,('sill',));fr+=cast(u+.22*w,z+.73*h,('frame',))
 for u in (2.,8.4,15.2,22.2,29.2,36.3,43.3,49.7):
  for z,h,w in R:
   wa+=cast(u,z+.40*h,('wall',));ba+=cast(u,z-.35,('brown',));ba+=cast(u,z-.84,('brown',))
 for u in (2.,15.,36.,50.,59.):ea+=cast(u,19.20,('brown',));ea+=cast(u,19.43,('sill',))
 for u,z in [(u,z)for u in (2.,15.,35.,49.)for z in (1.,2.6)]+[(u,z)for u in (52.,55.,59.)for z in (4.5,8.,11.,15.,18.)]:
  ok,p,n,i,o,_=scene.ray_cast(dg,f.p(u,.8,z),-f.n,distance=.9);assert ok and not o.get(MARK),(u,z,o and o.name);out+=1
 return {'new_closed_meshes':len(obs),'window_openings':len(WW),'native_glass':gl,'native_frame':fr,'native_sill':sl,'native_wall':wa,'native_belt':ba,'native_eave':ea,'outside_unchanged':out,'prior_template_hits':c['旧示意命中']}
