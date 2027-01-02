"""Senyuan real two-view blue garden name marker and partially observable curved stone seat."""
import math,hashlib,struct
from pathlib import Path
import bpy,bmesh
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
from refine_senyuan_dili import mesh,bv,signature
from leiyuan_north_walk import mat
from refine_dorm9_se_lower2025 import satellite_overlay
COL='森园 · 蓝色园名牌与西南弧形石坐凳'
GROUND='小花园 · 原边界草皮';HEDGE='分段绿篱（非逐株定位）'
P=Vector((313.85,173.18,0));U=Vector((41.565,.516,0)).normalized();N=Vector((U.y,-U.x,0));Z=Vector((0,0,1))
WIDTH=1.38
OUTER=((.30,-.010),(.30,.52),(-.26,1.06),(-.32,1.05),(-.32,-.010))
CENTER=Vector((304.35,173.87,0));RI=.92;RO=1.31;A0=-147.;A1=25.;TOP=.44;THICK=.125
SOURCE='校方011/63820730/r 与012/63820731/b：森园蓝牌；011/r与012/r同一砥砺前弧形石坐凳。2022景观命名、2022毕业林整理旁证；形位视觉估配，非测绘。'
def xyz(u,d,z):return P+U*u+N*d+Z*z
def ground(scene,p):
 g=scene.objects[GROUND];hit,q,*_=g.ray_cast(g.matrix_world.inverted()@Vector((p.x,p.y,2)),g.matrix_world.inverted().to_3x3()@(-Z),distance=3)
 assert hit,p;return (g.matrix_world@q).z
def box(c,name,verts,m):return mesh(c,name,verts,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],[m])
def sign_geometry(c,scene,z):
 blue=mat('森园园牌 · 深蓝烤漆',(.025,.24,.50));light=mat('森园园牌 · 浅灰下板',(.68,.69,.67));ink=mat('森园园牌 · 深灰山纹线',(.12,.15,.18));white=mat('森园园牌 · 米白题名',(.93,.94,.91))
 verts=[xyz(u,d,z+h) for u in (-WIDTH/2,WIDTH/2) for d,h in OUTER]
 body=mesh(c,'森园园牌 · 闭合斜顶折形箱体',verts,[(0,1,2,3,4),(9,8,7,6,5)]+[(i,(i+1)%5,(i+1)%5+5,i+5) for i in range(5)],[blue])
 bev=body.modifiers.new('薄边圆折','BEVEL');bev.width=.010;bev.segments=2
 panel=box(c,'森园园牌 · 浅色实体下板',[xyz(u,d,z+h) for d in (.301,.315) for u,h in ((-.56,.042),(.65,.042),(.65,.485),(-.56,.485))],light)
 # Editable geometric interpretation of the three observed nested mountain
 # line motifs, no reproduced photo or conjectured text/logo.
 cu=bpy.data.curves.new('森园园牌 · 三重山纹线','CURVE');cu.dimensions='3D';cu.bevel_depth=.0045;cu.bevel_resolution=1
 for cx,half,h in ((-.34,.23,.32),(0.,.30,.42),(.34,.23,.335)):
  for k in range(4):
   sp=cu.splines.new('POLY');sp.points.add(2)
   w=half-k*.034
   for p,(u,v) in zip(sp.points,((cx-w,.13),(cx,h-k*.032),(cx+w,.13))):p.co=(*xyz(u,.322,z+v),1.)
 for k in range(3):
  sp=cu.splines.new('POLY');sp.points.add(1)
  for p,u in zip(sp.points,(-.42+k*.05,.44-k*.05)):p.co=(*xyz(u,.322,z+.105-k*.018),1.)
 curve=bpy.data.objects.new(cu.name,cu);c.objects.link(curve);cu.materials.append(ink)
 rise=(Z*.54-N*.56).normalized();normal=U.cross(rise).normalized()
 assert normal.dot(N)>0
 f=bpy.data.fonts.load(str(Path(__file__).with_name('SenyuanSignTitle.otf')),check_existing=True)
 if not f.packed_file:f.pack()
 f.filepath="//SenyuanSignTitle.otf"
 text=bpy.data.curves.new('森园园牌 · 可编辑白色园名','FONT');text.font=f;text.body='森园';text.align_x='CENTER';text.align_y='CENTER';text.size=.31;text.space_character=1.15;text.extrude=.0017;text.materials.append(white)
 ob=bpy.data.objects.new(text.name,text);c.objects.link(ob)
 transform=Matrix((U,rise,normal)).transposed().to_4x4();transform.translation=xyz(0,.30,z+.52)+rise*.405+normal*.004;ob.matrix_world=transform
 return body,ob
def pt(a,r,z):
 a=math.radians(a);return CENTER+Vector((r*math.cos(a),r*math.sin(a),z))
def seat_geometry(c,z):
 stone=mat('森园弧凳 · 灰色石坐台',(.39,.40,.37));base=mat('森园弧凳 · 灰石支脚',(.32,.33,.31));n=47
 vs=[];fs=[]
 for i in range(n+1):
  a=A0+(A1-A0)*i/n
  vs.extend(pt(a,r,z+h) for r,h in ((RI,TOP-THICK),(RO,TOP-THICK),(RO,TOP),(RI,TOP)))
 for i in range(n):
  k=i*4
  for j in range(4):fs.append((k+j,k+(j+1)%4,k+4+(j+1)%4,k+4+j))
 fs.extend([(0,3,2,1),(n*4,n*4+1,n*4+2,n*4+3)])
 slab=mesh(c,'森园弧凳 · 连续可见石质坐面',vs,fs,[stone])
 # Two visible legs; don't fill unseen opposite side or invent additional legs.
 legs=[]
 for j,a in enumerate((-129.,-5.),1):
  aa=math.radians(a);r=Vector((math.cos(aa),math.sin(aa),0));t=Vector((-r.y,r.x,0));p=CENTER+r*((RI+RO)/2)
  v=[p+r*dr+t*dt+Z*(z+h) for h in (-.009,TOP-THICK+.006) for dr,dt in ((-.14,-.12),(.14,-.12),(.14,.12),(-.14,.12))]
  legs.append(box(c,f'森园弧凳 · 可见石支座{j}',v,base))
 return slab,legs
def nearby_collision(scene,c,solids):
 dg=bpy.context.evaluated_depsgraph_get()
 # Actual local world BVH for each new closed solid, then compare with every
 # evaluated visible near mesh and every actual nearby GN hedge instance.
 def geom(o,mat=None):
  ev=o.evaluated_get(dg);m=ev.to_mesh()
  try:
   w=mat if mat is not None else ev.matrix_world
   vs=[w@v.co for v in m.vertices];fs=[tuple(p.vertices) for p in m.polygons];return vs,fs
  finally:ev.to_mesh_clear()
 def box(vs):return tuple(min(v[k] for v in vs) for k in range(3)),tuple(max(v[k] for v in vs) for k in range(3))
 targets=[]
 for ob in solids:
  vs,fs=geom(ob);targets.append((ob.name,box(vs),BVHTree.FromPolygons(vs,fs)))
 def overlaps(a,b):return not any(a[0][k]>b[1][k]+.004 or b[0][k]>a[1][k]+.004 for k in range(3))
 def examine(label,vs,fs):
  if not vs or not fs:return 0
  bb=box(vs);possible=[t for t in targets if overlaps(t[1],bb)]
  if not possible:return 0
  tree=BVHTree.FromPolygons(vs,fs)
  for n,_,b in possible:assert not b.overlap(tree),(n,label)
  return 1
 n=inst=0
 # The exact published Sentinel optical overlay has no physical volume.
 # Validate all its metadata, geometry and transparent shader before exclusion;
 # a changed/misidentified object must fail rather than silently pass QA.
 sat=scene.objects.get('S2B_50TMK_20260923_0_L2A')
 if sat is not None:assert satellite_overlay(sat)
 for o in scene.objects:
  if o==sat or o.type!='MESH' or o.name in (GROUND,'OSM 校园地表','小花园',HEDGE) or o.hide_render or o.hide_get() or o in c.objects[:] or o.get('非实物参考') or '卫星' in o.name:continue
  corners=[o.matrix_world@Vector(p) for p in o.bound_box]
  if not any(overlaps(t[1],box(corners)) for t in targets):continue
  n+=examine(o.name,*geom(o))
 for i in dg.object_instances:
  if not i.is_instance or not i.parent or i.parent.original.name!=HEDGE:continue
  p=i.matrix_world.translation
  if not (300<p.x<318 and 169<p.y<177):continue
  m=i.object.data;vs=[i.matrix_world@v.co for v in m.vertices];fs=[tuple(p.vertices) for p in m.polygons]
  inst+=1;n+=examine('实际绿篱实例',vs,fs)
 assert inst>5
 return n,inst
def apply(scene):
 assert COL not in bpy.data.collections
 c=bpy.data.collections.new(COL);scene.collection.children.link(c);c['依据']=SOURCE
 c['界限']='仅清楚可辨大园名牌、石弧座和两显见脚；不推未识别蓝牌年份/校徽/细字/看不见的凳段。'
 sign_geometry(c,scene,ground(scene,P));seat_geometry(c,ground(scene,CENTER));bpy.context.view_layer.update();return check(scene)
def check(scene):
 c=bpy.data.collections[COL];assert len(c.objects)==7
 body=next(o for o in c.objects if '闭合斜顶' in o.name);panel=next(o for o in c.objects if '实体下板' in o.name);seat=next(o for o in c.objects if '连续可见石质' in o.name);legs=[o for o in c.objects if '可见石支座' in o.name]
 text,=[o for o in c.objects if o.type=='FONT'];assert text.data.body=='森园' and text.data.font.packed_file and text.data.font.packed_file.data==Path(__file__).with_name('SenyuanSignTitle.otf').read_bytes()
 solids=[body,panel,seat]+legs
 for o in solids:
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0,o.name;bm.free()
 dg=bpy.context.evaluated_depsgraph_get();z=ground(scene,P);g=ground(scene,CENTER)
 hits=0
 for u in (-.58,0,.58):
  for d in (-.24,0,.24):
   p=xyz(u,d,z);q,*_=bv(body).ray_cast(p+Z*2,-Z,3);assert q and q.z>z+.25
   ok,q,_,_,ob,_=scene.ray_cast(dg,p-Z*.025,Z,distance=.08);assert ok and ob==body and abs(q.z-z)<.022,(ob.name,q)
   hits+=1
 normal=text.matrix_world.to_3x3()@Z
 for u in (-.22,0,.22):
  p=text.matrix_world@Vector((u,0,0));q,*_=bv(body).ray_cast(p+normal*.09,-normal,.16);assert q and .001<(p-q).dot(normal)<.015
  hits+=1
 b=bv(seat)
 for a in [A0+3+i*(A1-A0-6)/48 for i in range(49)]:
  for r in (RI+.05,(RI+RO)/2,RO-.05):
   p=pt(a,r,g+1);q,*_=b.ray_cast(p,-Z,1);assert q and abs(q.z-g-TOP)<.001
   ok,q,_,_,o,_=scene.ray_cast(dg,p,-Z,distance=1);assert ok and o==seat,(a,r,o.name if ok else None)
   hits+=1
 for o,a in zip(legs,(-129.,-5.)):
  p=pt(a,(RI+RO)/2,g);g0=ground(scene,p);ok,q,_,_,ob,_=scene.ray_cast(dg,p-Z*.025,Z,distance=.08);assert ok and ob==o and abs(q.z-g0)<.022
  hits+=1
 n,inst=nearby_collision(scene,c,solids)
 return {'editable_objects':len(c.objects),'closed_solids':len(solids),'current_mesh_scene_support_probes':hits,'nearby_intersection_candidates':n,'evaluated_GN_hedge_instances':inst,'sign_center_xy':list(P)[:2],'seat_center_xy':list(CENTER)[:2]}
