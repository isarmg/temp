"""Two verified low planters adjacent to B028 NE screen, not other cropped beds."""
import bpy,bmesh,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_dorm9_se_lower2025 import satellite_overlay
from refine_dorm16_east_south import check as old_east_check
GROUP='学16东北角087 · 两处低石花池'
TAG='学16东北角087两石床'
PANO='https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/'
SOURCE=' ; '.join(PANO+str(i)+'/imgs/mobile_'+d+'.jpg'for i,d in((63820806,'f'),(63820804,'l'),(63820805,'b')))
OLDGRASS='学16北角087 · 连续草地';OLDBASE='学16北角087 · 柱脚浅石座';GROUND='OSM 校园地表';SAT='S2B_50TMK_20260923_0_L2A';ROOT='B028 · 学16楼 · w361378723'
NORTH=(110.15,112.87,106.68,107.95);EAST=(115.66,116.72,102.70,105.02)
TURF=(115.54,116.93,102.32,105.31)
GBASE=-.0205;GRASSTOP=.12;BOTTOM=.1195;TOP=.422;SOIL=.342;T=.12;Z=Vector((0,0,1))
NAMES=tuple('学16北角花池087 · '+k for k in ('北石池四边','东石池四边','两池深栽培面','东池草基','两池绿叶丛'))
STONE='学10西路107 · 连续低灰石缘';GRASS='学10西路107 · 连续草地';EARTH='学16北角花池087 · 暗土';LEAF='学16北角花池087 · 深草绿叶'
def tree(o,dg=None):
 e=o.evaluated_get(dg) if dg else o
 return BVHTree.FromPolygons([e.matrix_world@v.co for v in e.data.vertices],[tuple(p.vertices)for p in e.data.polygons],all_triangles=False)
def pre(scene):
 assert scene.objects[ROOT].get('档案编号')=='B028'
 dg=bpy.context.evaluated_depsgraph_get();sat=scene.objects.get(SAT)
 if sat:assert satellite_overlay(sat)
 oldg=tree(scene.objects[OLDGRASS],dg);oldb=tree(scene.objects[OLDBASE],dg);gt=tree(scene.objects[GROUND],dg);n=0
 for idx,(x0,x1,y0,y1)in enumerate((NORTH,TURF)):
  for i in range(7):
   x=x0+.025+(x1-x0-.05)*i/6
   for j in range(5):
    y=y0+.025+(y1-y0-.05)*j/4
    q=Vector((x,y,.29));hit,p,_,_,o,_=scene.ray_cast(dg,q,-Z,distance=.40)
    # Called after assembly too: allow only precisely this group above old support.
    if hit and o.get(TAG):
     # Native layer is independently proven by original object BVH below.
     pass
    else:
     assert hit and o.name==(OLDGRASS if idx==0 else GROUND),(x,y,o.name if hit else None)
    z=.12 if idx==0 else -.02;support=(oldg if idx==0 else gt).ray_cast(q,-Z,.4)[0];assert support is not None and abs(support.z-z)<.0001
    assert oldb.ray_cast(q,-Z,.4)[0]is None
    if idx==1:assert oldg.ray_cast(q,-Z,.4)[0]is None
    n+=3+(idx==1)
 bb=[scene.objects[OLDBASE].matrix_world@Vector(q)for q in scene.objects[OLDBASE].bound_box]
 assert min(p.x for p in bb)>NORTH[1]+.105
 return n
class Mesh:
 def __init__(self):self.v=[];self.f=[]
 def add(self,v,f):
  k=len(self.v);self.v.extend(Vector(q)for q in v);self.f.extend(tuple(k+i for i in q)for q in f)
 def box(self,x0,x1,y0,y1,z0,z1):
  self.add([(x,y,z)for z in(z0,z1)for x,y in((x0,y0),(x1,y0),(x1,y1),(x0,y1))],[(0,1,2,3),(7,6,5,4),(4,5,1,0),(5,6,2,1),(6,7,3,2),(7,4,0,3)])
 def blade(self,x,y,angle,h,r,w):
  # Simplified closed elongated leaf (three cross sections), not species or
  # individually photographed stems. No microscopic plant details.
  d=Vector((math.cos(angle),math.sin(angle),0));v=Vector((-d.y,d.x,0))
  points=[]
  for u,z,wi,th in((.025,SOIL-.002,w*.68,.006),(.11,SOIL+h*.70,w,.007),(r,SOIL+h,.004,.003)):
   p=Vector((x,y,z))+d*u
   points.extend(p+v*a+Z*b for a,b in((-wi/2,-th/2),(wi/2,-th/2),(wi/2,th/2),(-wi/2,th/2)))
  faces=[(0,1,2,3),(11,10,9,8)]
  for j in range(2):
   k=j*4;faces.extend((k+i,k+(i+1)%4,k+4+(i+1)%4,k+4+i)for i in range(4))
  self.add(points,faces)
 def emit(self,c,name,mat):
  me=bpy.data.meshes.new(name);me.from_pydata(self.v,[],self.f);me.update();bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
  o=bpy.data.objects.new(name,me);c.objects.link(o);me.materials.append(mat);o[TAG]=True;o['依据']=SOURCE
  return o
def geometry():
 north,east,soil,grass,leaves=[Mesh()for _ in NAMES]
 for g,(x0,x1,y0,y1)in((north,NORTH),(east,EAST)):
  for a,b,c,d in((x0,x1,y0,y0+T),(x0,x1,y1-T,y1),(x0,x0+T,y0+T,y1-T),(x1-T,x1,y0+T,y1-T)):
   g.box(a,b,c,d,BOTTOM,TOP)
  soil.box(x0+T,x1-T,y0+T,y1-T,BOTTOM,SOIL)
 grass.box(*TURF,GBASE,GRASSTOP)
 centres=[]
 for idx,(x0,x1,y0,y1)in enumerate((NORTH,EAST)):
  for i in range(5):
   factor=i/4
   cx=x0+.37+(x1-x0-.74)*factor if idx==0 else (x0+x1)/2
   cy=(y0+y1)/2 if idx==0 else y0+.37+(y1-y0-.74)*factor
   centres.append((cx,cy))
   for j in range(12):
    a=j*math.tau/12+.31*i
    h=.19+.045*((j*5+i*3)%4);r=.15+.023*((j+i)%4)
    leaves.blade(cx,cy,a,h,r,.035)
 return (north,east,soil,grass,leaves),centres
def material(name,rgb):
 m=bpy.data.materials.get(name)
 if m:return m
 m=bpy.data.materials.new(name);m.diffuse_color=(*rgb,1);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*rgb,1);p.inputs['Roughness'].default_value=.85
 return m
def display_support_contact(scene,screen_grass,planter):
 # Strict reciprocal legacy BVH exception ONLY for the verified old screen
 # grass slab supporting two exact new components at 0.5mm depth.
 if screen_grass.name!=OLDGRASS or planter.name not in(NAMES[0],NAMES[2]):return False
 c=bpy.data.collections.get(GROUP)
 assert c is not None and planter.name in c.objects and planter.get(TAG)
 assert screen_grass.name in scene.objects and planter.name in scene.objects
 actual=geometry()[0][NAMES.index(planter.name)]
 assert len(planter.data.vertices)==len(actual.v)
 assert all((planter.matrix_world@v.co-q).length<.00011 for v,q in zip(planter.data.vertices,actual.v))
 assert abs(min(q.z for q in actual.v)-BOTTOM)<.0001
 vv=[screen_grass.matrix_world@v.co for v in screen_grass.data.vertices]
 assert abs(max(q.z for q in vv)-GRASSTOP)<.0001
 assert 0<GRASSTOP-BOTTOM<.001
 dg=bpy.context.evaluated_depsgraph_get()
 assert tree(screen_grass,dg).overlap(tree(planter,dg))
 return True
def apply(scene):
 assert not bpy.data.collections.get(GROUP);n=pre(scene)
 c=bpy.data.collections.new(GROUP);scene.collection.children.link(c);c['依据']=SOURCE;c['范围']='东北角原屏后北长矩形池及东转角前短矩形池；两处低灰石缘、简化叶丛和东池近处小草基，不另造第三棵被裁切池、屏幕告示或未证植物。'
 mats=(bpy.data.materials[STONE],bpy.data.materials[STONE],material(EARTH,(.105,.083,.052)),bpy.data.materials[GRASS],material(LEAF,(.135,.293,.070)))
 parts,centres=geometry()
 for p,name,m in zip(parts,NAMES,mats):p.emit(c,name,m)
 bpy.context.view_layer.update();return check(scene)
def check(scene):
 n=pre(scene);c=bpy.data.collections[GROUP];assert {o.name for o in c.objects}==set(NAMES);dg=bpy.context.evaluated_depsgraph_get()
 parts,centres=geometry();trees=[]
 for name,p in zip(NAMES,parts):
  o=scene.objects[name];assert o.get(TAG) and o.visible_get() and len(o.data.vertices)==len(p.v)
  assert all((o.matrix_world@v.co-q).length<.00011 for v,q in zip(o.data.vertices,p.v))
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges)and bm.calc_volume(signed=True)>0;bm.free();trees.append(tree(o,dg))
 rays=0
 def hit(x,y,z,idx,top):
  nonlocal rays
  q=Vector((x,y,z));p=trees[idx].ray_cast(q,-Z,1.0)[0];assert p is not None and abs(p.z-top)<.0002
  yes,p,_,_,o,_=scene.ray_cast(dg,q,-Z,distance=1.)
  assert yes and o.name==NAMES[idx] and abs(p.z-top)<.0002,(x,y,o.name if yes else None)
  rays+=2
 for idx,(x0,x1,y0,y1)in enumerate((NORTH,EAST)):
  for i in range(7):
   x=x0+.08+(x1-x0-.16)*i/6
   for y in(y0+.055,y1-.055):hit(x,y,.90,idx,TOP)
  for i in range(5):
   y=y0+.15+(y1-y0-.30)*i/4
   for x in(x0+.055,x1-.055):hit(x,y,.90,idx,TOP)
  for x in(x0+T+.08,x1-T-.08):
   for y in(y0+T+.07,y1-T-.07):
    assert trees[idx].ray_cast(Vector((x,y,.9)),-Z,1)[0] is None
    # Interior corners are clear of the central leaves.
    hit(x,y,.90,2,SOIL);rays+=1
 for x,y in centres:
  p=trees[2].ray_cast(Vector((x,y,.33)),-Z,.3)[0]
  # Soil top .342 is above this start, so test actual planter fill from above.
  p=trees[2].ray_cast(Vector((x,y,.8)),-Z,.6)[0];assert p is not None and abs(p.z-SOIL)<.0002
  # Leaves emerge from soil through their actual base and retain planted top.
  leaf=trees[4].ray_cast(Vector((x+.026,y,.335)),Z,.45)[0]
  assert leaf is not None,(x,y);rays+=2
 for x,y in((TURF[0]+.03,103.4),(TURF[1]-.03,104.5),(116.2,TURF[2]+.03),(116.2,TURF[3]-.03)):
  hit(x,y,.29,3,GRASSTOP)
 # Exact native ground/old grass support only, no ordinary old geometry clashes.
 contacts=refs=collisions=0
 for o in scene.objects:
  if o.type!='MESH' or o.get(TAG) or o.hide_render or o.hide_viewport:continue
  bb=[o.matrix_world@Vector(q)for q in o.bound_box]
  for i,(name,p)in enumerate(zip(NAMES,parts)):
   if any(max(q[k]for q in bb)<min(q[k]for q in p.v)or min(q[k]for q in bb)>max(q[k]for q in p.v)for k in range(3)):continue
   if o.name==SAT:assert satellite_overlay(o);refs+=1;continue
   overlap=trees[i].overlap(tree(o,dg))
   if o.name==OLDGRASS and i in(0,2):
    assert overlap and display_support_contact(scene,o,scene.objects[name]);contacts+=1
   elif o.name==GROUND and i==3:
    assert overlap and abs(min(q.z for q in p.v)-GBASE)<.0001;contacts+=1
   else:assert not overlap,(name,o.name,len(overlap));collisions+=1
 assert contacts==3
 old=old_east_check(scene)
 return {'new_meshes':5,'observed_planters':2,'nominal_planter_total_area_m2':round(sum((b-a)*(d-c)for a,b,c,d in(NORTH,EAST)),3),'simplified_leaf_clumps':len(centres),'old_support_and_clearance_rays':n,'new_rim_soil_plant_rays':rays,'old_physical_bvh_clear':collisions,'explicit_ground_support_pairs':contacts,'reference_overlay_pairs':refs,'old_east_parts':len(old.objects)}
