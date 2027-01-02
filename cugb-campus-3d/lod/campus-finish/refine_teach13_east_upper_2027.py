"""B011 east upper back wall, two circular lights/windows and unguarded top eave.
Evidence: 2026-10-30 direct morning sun + independent east gallery panoramas.
No roof block, lower gallery, stair, other face or interior inference.
"""
import bpy,bmesh,math
from mathutils import Vector
from build_east_gate import Batches
from refine_teach13_east_galleries import walks,LEVELS,DEPTH
COL='B011 · 东上廊实景双圆窗与背墙'
MARK='B011东上廊2026实景'
MASK='教13东上三层已核窗（旧模板保留）'
PREFIX='东面侧入口（全景064） · '
OLD=('洞口背衬','玻璃','立框','横框','窗梃','横向窗扇梃','石质窗台')
MAT={'tile':'教13东廊 · 浅灰蓝小方砖','glass':'教13幕墙青灰玻璃','frame':'综合楼浅象牙侧框','metal':'窗扇浅金属框','soff':'教13东廊 · 乳灰板底','edge':'教13东廊 · 挑廊上沿浅石','trim':'教13东廊 · 圆形灯圈','lens':'教13东廊 · 乳白灯罩（不人为发光）'}
TOP=(.05,30.43,30.84,33.38)
CIRCLES=((2.13,32.12,1.12,.05,3.75),(28.43,32.12,1.12,26.75,30.43))
TOPRECT=((5.06,2.30,31.40,1.28),(15.26,3.35,31.40,1.28),(25.46,2.30,31.40,1.28))
MAIN=((8.42,2.28),(15.25,3.20),(24.55,2.30))
ROWS=tuple((z,6.65 if i==0 else .05,30.43,tuple((u,w,z+.49,1.40)for u,w in (MAIN if i==0 else ((4.45,1.35),)+MAIN)))for i,z in enumerate(LEVELS[-3:]))
EAVE=(3.32,27.12,30.56,30.79)

def local(e,p):return ((p.x-e.ax)*e.x+(p.y-e.ay)*e.y,(p.x-e.ax)*e.nx+(p.y-e.ay)*e.ny,p.z)
def ids_for(e,o):
 assert len(o.data.vertices)%8==0
 ids=[]
 for i in range(0,len(o.data.vertices),8):
  q=[local(e,o.matrix_world@o.data.vertices[i+j].co)for j in range(8)];a=min(x[0]for x in q);z=min(x[2]for x in q)
  if z>=24.3 or (z>=21.09 and a>=6.65):ids.extend(range(i,i+8))
 return ids

def apply_teach13_east_upper_2027(scene,layers):
 r,=[o for o in scene.objects if o.get('档案编号')=='B011'];assert r.get('地图ID')=='w244249221' and not bpy.data.collections.get(COL);e,l,u=walks(layers);assert e.nx>.999 and 30.48<e.l<30.51
 mats={k:bpy.data.materials.get(v)for k,v in MAT.items()};assert all(mats.values()),[k for k,v in mats.items()if not v]
 col=bpy.data.collections.new(COL);r.users_collection[0].children.link(col)
 col['证据']='校方2026-10-30 08:53:12拍摄的秋景17154949em2p；064/f,l,u及065/b,u东出口与连续八层挑廊独立定位；早晨东向直射、右侧阴影与照片一致。'
 col['范围']='顶部双圆三横、实见上三廊11窗、独立无遮栏顶檐和5底灯；原八廊、下五层、第三排左侧遮挡窗、西北南、屋面及设备不改。'
 for n in OLD:
  o=scene.objects[PREFIX+n];ids=ids_for(e,o);assert ids
  vg=o.vertex_groups.new(name=MASK);vg.add(ids,1,'REPLACE');m=o.modifiers.new(MASK,'MASK');m.vertex_group=vg.name;m.invert_vertex_group=True;o.modifiers.move(len(o.modifiers)-1,0)
 b=Batches(col)
 def box(n,k,a,d,z0,z1,n0,n1):
  assert d>a and z1>z0 and n1>n0
  e.box(b,'教13东实景 · '+n,mats[k],(a+d)/2,(n0+n1)/2,(z0+z1)/2,d-a,n1-n0,z1-z0)
 def prism(n,k,poly,n0,n1):
  # XY in the local facade is u,z; the front is +d.
  assert len(poly)>=3
  nv=len(poly);verts=[e.p(u,d,z)for d in(n0,n1)for u,z in poly]
  faces=[tuple(range(nv-1,-1,-1)),tuple(range(nv,2*nv)),*((i,(i+1)%nv,(i+1)%nv+nv,i+nv)for i in range(nv))]
  b.surf('教13东实景 · '+n,mats[k],verts,faces)
 def panel(n,a,d,p,q,windows):
  hs=tuple((u-w/2,u+w/2,z,z+h)for u,w,z,h in windows);cuts=sorted({p,q}|{z for _,_,p,q in hs for z in(p,q)})
  assert cuts[0]==p and cuts[-1]==q
  for lo,hi in zip(cuts,cuts[1:]):
   x=a
   for l,u in sorted([(l,u)for l,u,p,q in hs if p<(lo+hi)/2<q]+[(d,d)]):
    assert l>x-1e-6
    if l>x+1e-6:box(n,'tile',x,l,lo,hi,.127,.255)
    x=u
 def rect(n,x,w,p,h,three=False):
  a,d=x-w/2,x+w/2;q=p+h
  box(n+'玻璃','glass',a+.04,d-.04,p+.045,q-.045,.137,.166)
  for l,u in ((a,a+.052),(d-.052,d)):box(n+'框','frame',l,u,p,q,.164,.220)
  for lo,hi in ((p,p+.054),(q-.054,q),(p+.72*h-.026,p+.72*h+.026)):box(n+'框','frame',a+.052,d-.052,lo,hi,.164,.220)
  for t in ((1/3,2/3) if three else(.5,)):
   u=a+t*w;box(n+'梃','metal',u-.026,u+.026,p+.055,q-.055,.164,.224)
  box(n+'窗沿','frame',a-.045,d+.045,p-.035,p,.15,.243)
 # Top band between two rounded window panels, each panel is closed wedges
 # meeting a true circular aperture, not black disks stuck over opaque wall.
 _,_,z0,z1=TOP;panel('顶部中段浅砖',3.75,26.75,z0,z1,TOPRECT)
 for i,(x,w,p,h)in enumerate(TOPRECT,1):rect(f'顶部实证横窗{i:02d} · ',x,w,p,h,w>3)
 for i,(cx,cz,rad,a,d)in enumerate(CIRCLES,1):
  # rays through all four bounding rectangle corners preserve the exact outer
  # rectangle without an artificial scalloped edge.
  angles={2*math.pi*j/96 for j in range(96)}|{math.atan2(z-cz,u-cx)%(2*math.pi)for u,z in ((a,z0),(d,z0),(d,z1),(a,z1))}
  angles=sorted(angles)
  def inner(t,r=rad):return(cx+r*math.cos(t),cz+r*math.sin(t))
  def outer(t):
   dx,dz=math.cos(t),math.sin(t);fac=min(*([(d-cx)/dx]if dx>1e-10 else[(a-cx)/dx]if dx<-1e-10 else[1e9]),*([(z1-cz)/dz]if dz>1e-10 else[(z0-cz)/dz]if dz<-1e-10 else[1e9]));return(cx+fac*dx,cz+fac*dz)
  for p,q in zip(angles,angles[1:]+[angles[0]+2*math.pi]):
   prism(f'顶部圆窗{i:02d} · 真圆石框周墙','tile',[inner(p),outer(p),outer(q),inner(q)],.127,.255)
   prism(f'顶部圆窗{i:02d} · 浅白实体圆环','frame',[inner(p,rad-.074),inner(p),inner(q),inner(q,rad-.074)],.17,.282)
  rr=rad-.075;prism(f'顶部圆窗{i:02d} · 圆形玻璃','glass',[inner(p,rr)for p in angles],.137,.166)
  for k in (-.35,.35):
   off=k*rr;span=math.sqrt(rr*rr-off*off);u=cx+off;z=cz+off
   box(f'顶部圆窗{i:02d} · 白色格梃','frame',u-.028,u+.028,cz-span,cz+span,.165,.236)
   box(f'顶部圆窗{i:02d} · 白色格梃','frame',cx-span,cx+span,z-.028,z+.028,.165,.236)
 for i,(z,a,d,ww)in enumerate(ROWS,6):
  panel(f'东廊{i:02d}实见背墙',a,d,z+.12,z+2.87,ww)
  for j,(x,w,p,h)in enumerate(ww,1):rect(f'东廊{i:02d}实见背窗{j:02d} · ',x,w,p,h,w>2.6)
 # The highest canopy is visible, but is not a ninth occupied balcony.
 a,d,p,q=EAVE;box('最上方无栏连续实景顶檐','soff',a,d,p,q,-.132,DEPTH-.035)
 box('最上方无栏顶檐浅边','tile',a,d,p,q+.065,DEPTH-.15,DEPTH)
 for i,x in enumerate((5.55,11.8,15.25,18.9,24.65),1):
  e.tube(b,f'无遮栏顶檐灯{i}圈',mats['trim'],(x,1.20,p-.024),(x,1.20,p+.006),.105,.105,20)
  e.tube(b,f'无遮栏顶檐灯{i}罩',mats['lens'],(x,1.20,p-.030),(x,1.20,p-.012),.079,.079,20)
 for o in b.flush():
  world=o.matrix_world.copy();o.parent=r;o.matrix_parent_inverse=r.matrix_world.inverted();o.matrix_world=world;o[MARK]=True
  bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(o.data);bm.free()
 bpy.context.view_layer.update();return check_teach13_east_upper_2027(scene,layers)

def check_teach13_east_upper_2027(scene,layers):
 r,=[o for o in scene.objects if o.get('档案编号')=='B011'];e,l,u=walks(layers);col=bpy.data.collections[COL];obs=list(col.objects);assert all(o.type=='MESH'and o.parent==r and o.get(MARK)for o in obs)
 for o in obs:
  bm=bmesh.new();bm.from_mesh(o.data);assert all(x.is_manifold for x in bm.edges)and bm.calc_volume(signed=True)>0,o.name;bm.free()
 for k in OLD:
  o=scene.objects[PREFIX+k];vg=o.vertex_groups[MASK];assert [x.index for x in o.data.vertices if any(g.group==vg.index and g.weight>.99 for g in x.groups)]==ids_for(e,o)
  assert o.modifiers[MASK].invert_vertex_group and o.modifiers[MASK].show_viewport
 dg=bpy.context.evaluated_depsgraph_get();n=Vector((e.nx,e.ny,0));gg=fr=cir=ri=wa=light=canopy=off=0
 def cast(x,z,word):
  ok,p,n0,j,o,_=scene.ray_cast(dg,Vector(e.p(x,.60,z)),-n,distance=.65);assert ok and o.get(MARK)and word in o.name,(x,z,word,o and o.name);return local(e,p)[1]
 for x,w,p,h in TOPRECT+tuple(w for _,_,_,ws in ROWS for w in ws):
  for t in (-.20,.20):assert .163<cast(x+t*w,p+.43*h,'玻璃')<.169;gg+=1
  assert .218<cast(x-w/2+.026,p+.42*h,'框')<.224;fr+=1
 for i,(cx,cz,r0,a,d)in enumerate(CIRCLES,1):
  for x,z in ((cx,cz),(cx-.6,cz),(cx+.6,cz),(cx,cz-.6),(cx,cz+.6)):
   assert .163<cast(x,z,f'圆窗{i:02d} · 圆形玻璃')<.169;cir+=1
  for x,z in((cx+r0-.035,cz),(cx-r0+.035,cz),(cx,cz+r0-.035),(cx,cz-r0+.035)):
   assert .28<cast(x,z,f'圆窗{i:02d} · 浅白实体圆环')<.285;ri+=1
  assert .234<cast(cx+.35*(r0-.075),cz,'白色格梃')<.239;fr+=1
 for x,z in((.25,32.0),(3.6,32.0),(11.,32.0),(21.,32.0),(26.70,32.0),(30.2,32.0),(7.,22.15),(11.,25.5),(19.,28.7)):
  assert .252<cast(x,z,'墙' if z<30 else ('周墙' if x<3.75 or x>26.75 else '浅砖'))<.257;wa+=1
 for x in (5.55,11.8,15.25,18.9,24.65):
  h,p,n0,j,o,_=scene.ray_cast(dg,Vector(e.p(x,1.20,EAVE[2]-.075)),Vector((0,0,1)),distance=.13)
  assert h and o.get(MARK) and '灯' in o.name and '罩'in o.name,(x,o and o.name);light+=1
 for x in (5.,12.,20.,25.):
  h,p,n0,j,o,_=scene.ray_cast(dg,Vector(e.p(x,1.60,EAVE[3]+.15)),Vector((0,0,-1)),distance=.24);assert h and o.get(MARK) and '连续实景顶檐'in o.name;canopy+=1
 for x,z in((4.85,21.9),(4.8,18.9),(9.,11.9),(21.4,15.4),(28.7,25.75),(28.6,28.0)):
  if z>=24:continue # observed shell covers the blank here; use lower/occluded checks only
  h,p,n0,j,o,_=scene.ray_cast(dg,Vector(e.p(x,.60,z)),-n,distance=.65);assert h and not o.get(MARK),(x,z,o and o.name);off+=1
 return {'new_closed_meshes':len(obs),'circle_windows':len(CIRCLES),'top_horizontal_windows':len(TOPRECT),'upper_gallery_windows':sum(len(w)for _,_,_,w in ROWS),'glass_rays':gg,'frame_rays':fr,'circle_rays':cir,'rim_rays':ri,'wall_rays':wa,'top_eave_support_rays':canopy,'top_eave_lights':light,'outside_old_controls':off,'old_masked_objects':len(OLD)}
