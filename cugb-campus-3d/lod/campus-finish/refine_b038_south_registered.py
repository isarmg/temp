"""B038 south upper facade: three independent school panoramas registered to 34m nominal roof.
Original six editable south meshes are hidden, NOT removed; exact historical
check restored temporarily; current upper geometric panels independently verified.
"""
import bpy,bmesh,hashlib,struct,json,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_b038_south import SCOPE,axes,material
import refine_b038_height as height
COL='B038 · 南墙三站注册上部窗带'
MARK='B038南墙三站当前征象'
# Nominal representative visible white balcony fields, paired 098/099
# and corroborated independently where unoccluded in 100. Not cadastral widths.
# Only rows 7,8 where at least one independent station explicitly reveals them.
WHITE=((.25,4.35,6),(6.65,10.65,6),(13.05,19.65,8),(21.75,28.65,6),
       (34.75,38.85,6),(41.35,44.85,6),(45.45,49.05,6),(52.2,55.85,6),
       (58.0,64.6,6),(67.65,73.55,7),(79.8,83.3,7),(86.0,89.65,8),
       (90.6,94.1,8),(97.0,100.3,8),(102.65,109.4,8),(112.15,118.9,8),
       (124.85,128.0,7),(130.7,133.60,6))
CENTERS=(32.05,29.35,26.62,23.90,21.17,18.44,15.73,13.02)
A,T,N,W=axes();UP=Vector((0,0,1));TOP=34.
def p(u,z,d):return A+u*T+z*UP+d*N
def sig(o):
 h=hashlib.sha256(repr((o.name,tuple(tuple(r) for r in o.matrix_world),tuple(m.name for m in o.data.materials))).encode())
 for v in o.data.vertices:h.update(struct.pack('<3f',*v.co))
 for f in o.data.polygons:h.update(struct.pack('<i'+'i'*len(f.vertices),f.material_index,*f.vertices))
 return h.hexdigest()
class Builder:
 def __init__(self,c):self.c=c;self.data={}
 def box(self,name,mat,u0,u1,z0,z1,d0,d1):
  assert 0<=u0<u1<W and -.027<=z0<z1<=TOP and -.03<=d0<d1<.40,(name,u0,u1,z0,z1,d0,d1)
  vv,ff,ids,mats=self.data.setdefault(name,([],[],[],[]))
  if mat not in mats:mats.append(mat)
  k=len(vv)
  vv.extend(tuple(p(u,z,d)) for d in (d0,d1) for u,z in ((u0,z0),(u1,z0),(u1,z1),(u0,z1)))
  ff.extend(tuple(k+i for i in q) for q in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)))
  ids.extend([mats.index(mat)]*6)
 def done(self):
  out=[]
  for tag,(vv,ff,ids,mats) in self.data.items():
   name='B038南面新 · '+tag;m=bpy.data.meshes.new(name);m.from_pydata(vv,[],ff);m.update()
   for ma in mats:m.materials.append(ma)
   for f,i in zip(m.polygons,ids):f.material_index=i
   bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));assert all(e.is_manifold for e in bm.edges) and bm.calc_volume()>0;bm.to_mesh(m);bm.free()
   ob=bpy.data.objects.new(name,m);self.c.objects.link(ob);ob[MARK]=tag;out.append(ob)
  return out
def old_parts():return list(bpy.data.collections[SCOPE].objects)
def show(o,state):
 o.hide_render=not state;o.hide_set(not state)
def red_fields():
 out=[]
 for (a,b,n),(c,d,n2) in zip(WHITE,WHITE[1:]):
  gap=c-b
  if gap<1.45:continue
  k=2 if gap>=4.4 else 1
  wid=min(1.65 if k==2 else 1.45,gap/k*.68)
  for j in range(k):
   u=b+(j+.5)*gap/k
   out.append((u-wid/2,u+wid/2,min(n,n2)))
 return out
RED=red_fields()
def _probe(scene,u,z,d=.55):
 dg=bpy.context.evaluated_depsgraph_get();ok,q,_,_,ob,_=scene.ray_cast(dg,p(u,z,d),-N,distance=.60)
 return (ob[MARK] if ob and ob.get(MARK) else ob.name if ob else None,q) if ok else (None,None)
def other_rays(root):
 # Exact current other three walls and roof sampled independently.
 for k,r in enumerate(height.grid(root)):
  if r[0]=='wall0' or k%7:continue
  kind,q,d,dist=r
  q=q+UP*height.DELTA if kind=='roof' else height.S@q
  yield kind,q,d,dist
def read_other(scene,root):
 out=[]
 for kind,q,d,dist in other_rays(root):
  hit=height._cast(scene,(kind,q,d,dist))
  out.append([kind,hit[0],list(hit[1])] if hit else [kind,None,None])
 return out
def old_check(scene,layers):
 originals=old_parts();new=list(bpy.data.collections[COL].objects)
 try:
  for o in originals:show(o,True)
  for o in new:show(o,False)
  bpy.context.view_layer.update()
  return height.current_check(scene,layers,check_history=True)
 finally:
  for o in originals:show(o,False)
  for o in new:show(o,True)
  bpy.context.view_layer.update()
def apply(scene,layers):
 root=height.rootof(scene);assert root[height.MARK] and root[height.ROOF]==TOP and not bpy.data.collections.get(COL)
 olds=old_parts();assert len(olds)==6 and all(not o.hide_get() and not o.hide_render for o in olds)
 bpy.context.view_layer.update()
 c=bpy.data.collections.new(COL);scene.collection.children.link(c)
 c['说明']='2023校方098/099/100独立两屋缘角注册；当前34m名义高度仅校正可辨上窗和不等宽阳台；不推断整楼层数/低部门窗。'
 c['原六网格']=json.dumps({o.name:sig(o) for o in olds},ensure_ascii=False)
 c['保留三面和屋顶探针']=json.dumps(read_other(scene,root),ensure_ascii=False)
 b=Builder(c)
 base=material('B038南面新 · 暖赭红底墙',(.36,.149,.084),.82)
 upper=material('B038南面新 · 红砖屋缘',(.42,.188,.107),.81)
 pale=material('B038南面新 · 浅灰封阳台',(.63,.62,.57),.79)
 frame=material('B038南面新 · 银灰框',(.66,.67,.63),.58,.12)
 dark=material('B038南面新 · 深色窗槽',(.09,.103,.112),.85)
 glass=[material('B038南面新 · 青灰玻璃'+str(i),v,.32,.08) for i,v in enumerate(((.12,.18,.21),(.16,.205,.23),(.09,.14,.17),(.20,.22,.23)))]
 b.box('保守暖砖基面',base,.04,W-.04,-.025,33.99,-.021,.017)
 b.box('保守暖砖基面',upper,.04,W-.04,32.94,33.98,.018,.12)
 # White balcony fields: visible glass strip above shallow opaque white parapet.
 for i,(u0,u1,nrows) in enumerate(WHITE):
  wid=u1-u0;panes=max(3,round(wid/.92))
  for j,z in enumerate(CENTERS[:nrows]):
   # Nominal projection, not asserted measured balcony depth.
   d=.19+(i%3)*.015
   b.box('浅灰封阳台实面',pale,u0,u1,z-1.96,z-.60,.020,d+.065)
   b.box('窗暗槽',dark,u0,u1,z-.60,z+.59,.020,d+.01)
   for k in range(panes):
    l=u0+wid*k/panes;r=u0+wid*(k+1)/panes
    b.box('青灰玻璃',glass[(i*7+j*3+k)%4],l+.055,r-.055,z-.54,z+.53,d+.011,d+.033)
    b.box('银灰窗框',frame,l,l+.055,z-.60,z+.59,d+.016,d+.057)
   b.box('银灰窗框',frame,u1-.055,u1,z-.60,z+.59,d+.016,d+.057)
   for zz in (z-.60,z+.535):
    b.box('银灰窗框',frame,u0,u1,zz,zz+.055,d+.016,d+.057)
 # Red masonry gaps carry visibly distinct narrow window fields; preserve
 # wide-vs-narrow rhythm without inventing apartment or vent layout.
 for i,(u0,u1,nrows) in enumerate(RED):
  for j,z in enumerate(CENTERS[:nrows]):
   cz=z-.05
   b.box('砖带窄窗暗槽',dark,u0-.045,u1+.045,cz-.62,cz+.62,.019,.074)
   b.box('砖带窄窗框',frame,u0,u1,cz-.58,cz+.58,.075,.103)
   m=(u0+u1)/2
   for k,(l,r) in enumerate(((u0,m),(m,u1))):
    b.box('砖带窄窗玻璃',glass[(i+j+k+1)%4],l+.045,r-.045,cz-.52,cz+.52,.104,.13)
 new=b.done()
 bpy.context.view_layer.update()
 for o in olds:show(o,False)
 bpy.context.view_layer.update()
 return check(scene,layers)
def check(scene,layers,check_old=True):
 root=height.rootof(scene);c=bpy.data.collections[COL];orig=old_parts();new=list(c.objects)
 assert root[height.MARK] and root[height.ROOF]==TOP and len(orig)==6
 assert json.loads(c['原六网格'])=={o.name:sig(o) for o in orig}
 assert all(o.hide_get() and o.hide_render for o in orig)
 assert len(new)==8
 for o in new:
  assert not o.hide_get() and not o.hide_render and o.parent is None
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume()>0;bm.free()
  for v in o.data.vertices:
   q=o.matrix_world@v.co-A;assert -.027-.0003<=q.z<=TOP+.0003 and -.031<=q.dot(N)<=.40 and -.001<q.dot(T)<W+.001
  assert o.get(MARK)
 # Compare untouched current three facades and roof against actual pre-change
 # hits. No current geometry can leak around the former facade or above roof.
 actual=read_other(scene,root);old=json.loads(c['保留三面和屋顶探针']);assert len(actual)==len(old)
 for x,y in zip(actual,old):
  assert x[:2]==y[:2],(x,y)
  if x[2]:assert (Vector(x[2])-Vector(y[2])).length<.001,(x,y)
 wp=gp=rp=neutral=0
 for lo,hi,nrows in WHITE:
  wid=hi-lo;panes=max(3,round(wid/.92))
  for z in CENTERS[:nrows]:
   for s in (.22,.50,.78):
    k,q=_probe(scene,lo+wid*s,z-1.25);assert k=='浅灰封阳台实面',(lo,hi,z,k,q);wp+=1
   for j in (0,panes//2,panes-1):
    u=lo+wid*(j+.5)/panes;k,q=_probe(scene,u,z);assert k=='青灰玻璃',(u,z,k,q);gp+=1
 for lo,hi,nrows in RED:
  for z in CENTERS[:nrows]:
   for f in (.25,.75):
    k,q=_probe(scene,lo+(hi-lo)*f,z-.05);assert k=='砖带窄窗玻璃',(lo,hi,z,k,q);rp+=1
 for u in (2,20,38,65,84,110,132):
  for z in (3.0,6.5,9.0):
   k,q=_probe(scene,u,z);assert k=='保守暖砖基面',(u,z,k,q);neutral+=1
 historical=old_check(scene,layers) if check_old else {}
 return dict(new_visible_editable_meshes=len(new),archived_original_south_meshes=6,visible_white_bands=len(WHITE),visible_red_window_axes=len(RED),white_panels=sum(n for _,_,n in WHITE),white_panel_scene_rays=wp,balcony_glass_scene_rays=gp,red_glass_scene_rays=rp,unknown_low_wall_controls=neutral,unchanged_other_facades_roof_rays=len(actual),historical_height=historical,nominal_unchanged_roof=TOP)
