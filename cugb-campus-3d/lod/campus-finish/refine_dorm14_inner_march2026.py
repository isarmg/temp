"""B014 south wing: additional eight clearly visible units and two dark fascia continuations."""
import bpy,bmesh,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_dorm14_plaza2026 import A,U,N,V,W,Z,ROWS,PAIR,P,EAST,SOUTH,Mesh,pt,original,check as check_old, COL as PRIOR
GROUP='B014 · 学14南翼内庭深段 · 2026三月实景'
TAG='学14南翼三月深段'
SOURCE='https://www.cugb.edu.cn/u/cms/www/202603/24085558081v.jpg'
SECOND='https://www.cugb.edu.cn/u/cms/www/202605/13161042jn2e.jpg'
SKIRT='翼端封窗下 · 连续厚红砖裙';ROOF='屋面 · 红褐压边'
NEWPAIR=(12.08,12.85)
# Actual complete building edges, but do not claim uncertain wrap onto next walls.
EN=(8.704, (Vector((*EAST,0))-A).length-.300)
EW=(11.004, (Vector((*SOUTH,0))-A).length-.300)
NAMES=('朝北暗檐延续','朝西暗檐延续','八台深段外机壳','八个圆风扇暗面','外机横向细格','十六组短支架')
def old_part(part):
 return next(o for o in bpy.data.collections[PRIOR].objects if o.get('part')==part)
def mesh(o,dg=None):
 e=o.evaluated_get(dg)if dg else o
 return BVHTree.FromPolygons([e.matrix_world@q.co for q in e.data.vertices],[tuple(p.vertices)for p in e.data.polygons],all_triangles=False)
def proj(p,u=U,n=N):return ((p-A).dot(u),(p-A).dot(n),p.z)
def pre(scene):
 original(scene)
 prior=check_old(scene)
 assert prior['photo_visible_units']==8 and prior['ray_probes']==22
 dg=bpy.context.evaluated_depsgraph_get();sk=mesh(scene.objects[SKIRT],dg);wall=mesh(scene.objects['庭院墙体 · 暖红砖薄壳'],dg)
 n=0
 for row in ROWS:
  z=row-1.13
  for s in NEWPAIR:
   for dx in(-.25,0,.25):
    p=sk.ray_cast(pt(s+dx,.85,z),-N,1)[0];assert p is not None and abs(proj(p)[1]-.2385)<.001
    p=wall.ray_cast(pt(s+dx,.85,z),-N,1)[0];assert p is not None and abs(proj(p)[1]-.09)<.002;n+=2
 for part,u,nv,start in(('朝北内庭可见暗檐',U,N,EN[0]),('朝西短墙可见暗檐',V,W,EW[0])):
  o=old_part(part);q=[proj(o.matrix_world@v.co,u,nv)for v in o.data.vertices]
  assert abs(max(p[0]for p in q)-(start-.004))<.001
  assert abs(min(p[1]for p in q)-.211)<.001 and abs(max(p[1]for p in q)-.275)<.001
  n+=1
 roof=mesh(scene.objects[ROOF],dg)
 for u,nv,limits in((U,N,EN),(V,W,EW)):
  a,b=limits
  for ss in(a+.03,(a+b)/2,b-.03):
   q=roof.ray_cast(pt(ss,.8,15.10,u,nv),-nv,1)[0]
   assert q is not None and .15<proj(q,u,nv)[1]<.211,(ss,q)
   n+=1
 return n,prior
def parts():
 capN,capW,units,holes,slats,brackets=[Mesh()for i in range(6)]
 capN.box(*EN,.211,.275,14.84,15.205)
 capW.box(*EW,.211,.275,14.84,15.205,V,W)
 for row in ROWS:
  z=row-1.13
  for s in NEWPAIR:
   units.box(s-.345,s+.345,.246,.555,z-.235,z+.235)
   holes.disc(s-.045,z,.183,.554,.570)
   for j in range(11):
    dh=-.15+j*.03;half=math.sqrt(.165**2-dh**2)
    slats.box(s-.045-half,s-.045+half,.570,.590,z+dh-.007,z+dh+.007)
   for dx in(-.25,.25):
    # Only two deliberately embedded mounting-foot rear faces per unit;
    # old measured outer skirt face d=.2385, insertion <=1mm.
    brackets.box(s+dx-.022,s+dx+.022,.2375,.55,z-.282,z-.236)
 return capN,capW,units,holes,slats,brackets
def apply(scene):
 assert not bpy.data.collections.get(GROUP);pre(scene)
 c=bpy.data.collections.new(GROUP);scene.collection.children.link(c);c['来源']=SOURCE+' ; '+SECOND;c['范围']='三月落叶实见南翼内庭靠深端另一列八台外机及朝北、朝西暗檐连续末段。沿旧楼体和旧近角组件估配，不增室内、不改旧窗及旧檐。'
 mats=tuple(old_part(p).data.materials[0] for p in ('朝北内庭可见暗檐','朝西短墙可见暗檐','八台外机壳','八个圆风扇暗面','外机横向细格','十六组短支架'))
 for p,k,m in zip(parts(),NAMES,mats):
  o=p.install(c,'三月深段 · '+k,m);o.name=GROUP+' · '+k;o.data.name=o.name;o[TAG]=k;o['来源']=SOURCE
 bpy.context.view_layer.update()
 return check(scene)
def check(scene):
 support,old=pre(scene);c=bpy.data.collections[GROUP];assert len(c.objects)==6
 dg=bpy.context.evaluated_depsgraph_get();trees={}
 for o,p in zip([next(o for o in c.objects if o.get(TAG)==k)for k in NAMES],parts()):
  assert o.visible_get() and not o.hide_render and len(o.data.vertices)==len(p.v)
  assert all((o.matrix_world@v.co-q).length<.00008 for v,q in zip(o.data.vertices,p.v))
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0;bm.free()
  trees[o[TAG]]=mesh(o,dg)
 tests=0
 def hit(k,p,d):return trees[k].ray_cast(p,d,1)[0]
 sk=mesh(scene.objects[SKIRT],dg)
 for row in ROWS:
  z=row-1.13
  for s in NEWPAIR:
   for dx,expected,k in((0,.555,NAMES[2]),(-.045,.570,NAMES[3]),(-.045,.59,NAMES[4])):
    p=hit(k,pt(s+dx,.9,z),-N);assert p is not None and abs(proj(p)[1]-expected)<.001;tests+=1
   for dx in(-.25,.25):
    zz=z-.259;p=hit(NAMES[5],pt(s+dx,.9,zz),-N);assert p is not None and abs(proj(p)[1]-.55)<.001
    p=sk.ray_cast(pt(s+dx,.9,zz),-N,1)[0];assert p is not None and abs(proj(p)[1]-.2385)<.001;tests+=2
   # No old visible glazing newly obscured: exact skirt-mounted device below each window.
   assert hit(NAMES[2],pt(s,.9,row),-N) is None;tests+=1
 for k,u,n,limits,op in((NAMES[0],U,N,EN,'朝北内庭可见暗檐'),(NAMES[1],V,W,EW,'朝西短墙可见暗檐')):
  a,b=limits;ot=mesh(old_part(op),dg)
  for s in(a+.01,(a+b)/2,b-.01):
   p=hit(k,pt(s,.8,15.,u,n),-n);assert p is not None and abs(proj(p,u,n)[1]-.275)<.001;tests+=1
  assert hit(k,pt(a-.002,.8,15.,u,n),-n) is None and ot.ray_cast(pt(a-.002,.8,15.,u,n),-n,1)[0] is None
  assert ot.ray_cast(pt(a-.010,.8,15.,u,n),-n,1)[0] is not None;tests+=3
 # Actual nearby visible physical mesh collisions, with only exact old skirt mounting-foot
 # contact permitted; its surface band depth verified separately above.
 collisions=contacts=0
 for o in scene.objects:
  if o.type!='MESH' or o.get(TAG) or o.hide_render or o.hide_viewport:continue
  ob=[o.matrix_world@Vector(q)for q in o.bound_box]
  for k,t in trees.items():
   q=next(p for p in c.objects if p.get(TAG)==k);bb=[q.matrix_world@Vector(v)for v in q.bound_box]
   if any(max(v[i]for v in ob)<min(v[i]for v in bb)or min(v[i]for v in ob)>max(v[i]for v in bb)for i in range(3)):continue
   other=mesh(o,dg);x=t.overlap(other)
   if o.name==SKIRT and k==NAMES[5]:
    assert x and all(.2374<=proj(q.matrix_world@p.co)[1]<=.5501 for p in q.data.vertices);contacts+=1
   else:assert not x,(k,o.name,len(x));collisions+=1
 assert contacts==1
 return {'new_meshes':6,'new_units':8,'old_units':old['photo_visible_units'],'dark_fascia_extension_m':round(EN[1]-EN[0]+EW[1]-EW[0],3),'actual_old_support_rays':support,'new_entity_rays':tests,'old_physical_bvh':collisions,'intentional_exact_skirt_contact':contacts,'old_checks':old}
