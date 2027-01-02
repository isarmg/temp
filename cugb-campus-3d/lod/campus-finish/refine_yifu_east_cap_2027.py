"""B017 Academy Road east upper crown, independent current shield bay.
Current dated autumn corner + older independent road views resolve direction,
projection, continuous north blank zone and nominal group cadence.
"""
import bpy,bmesh,math
from mathutils import Vector,Matrix
from refine_yifu import frame,WIDTH,END_D,FRONT,LINTEL,ROOF
from facade_landmarks import Batches
from campus_crest import add_crest,OFFICIAL
from refine_east_signs import circle
COL='B017 · 学院路东高墙实景 | 双色盾徽与北端实墙'
MARK='B017东高墙2026实景'
PREFIX='B017 · 东墙推演 · '
MASK='东高墙实景校正（原网格保留）'
FULL=('浅灰檐墙','檐窗玻璃','悬挑檐腹','压顶')
UPPER=('窗框','窗台','铝压边')
END=31.30;FACE=1.37
ROWS=(32.46,36.30,40.14)
AXES=tuple(1.12+i*(30.15-1.12)/16 for i in range(17))
WINDOWS=tuple((x-.46,x+.46,z,z+2.74)for i,z in enumerate(ROWS)for j,x in enumerate(AXES)if i==0 or j>=4)
BAY=(.90,7.55,36.30,42.88)
BADGE_CENTER=4.225;BADGE_Z=39.61;BADGE_WIDTH=5.75
PHOT='https://www.cugb.edu.cn/u/cms/www/202611/171549438lut.jpg'
MATS={'pale':'逸夫楼 · 干挂石灰岩1','grey':'逸夫楼 · 上带浅灰板1','glass':'逸夫高墙 · 反光的灰蓝玻璃','trim':'逸夫高墙 · 深灰窄窗框','soff':'逸夫楼 · 底檐铝板','roof':'逸夫楼 · 细灰花岗岩','light':'逸夫楼 · 阳极铝','blue':'逸夫高墙 · 蓝紫烤漆盾面','paper':'逸夫高墙 · 浅色铭纹','silver':'逸夫高墙 · 淡银色徽缘'}
def basis(scene,layers):
 c,u,v=frame(layers);r,=[o for o in scene.objects if o.get('档案编号')=='B017'];assert r.get('地图ID')=='w244249228';return r,c,u,v

def mask_ids(o):
 if o.name[len(PREFIX):] in FULL:return list(range(len(o.data.vertices)))
 assert len(o.data.vertices)%8==0
 return [i+j for i in range(0,len(o.data.vertices),8)if min((o.matrix_world@o.data.vertices[i+j].co).z for j in range(8))>31.9 for j in range(8)]

def apply_yifu_east_cap_2027(scene,layers):
 r,c,u,v=basis(scene,layers);assert not bpy.data.collections.get(COL);mats={k:bpy.data.materials.get(v)for k,v in MATS.items()};assert all(mats.values())
 col=bpy.data.collections.new(COL);r.users_collection[0].children.link(col)
 col['证据']=PHOT+'（2026-10-30秋景），2023-01-06与2020-03-11学院路独立斜视确认东墙方向、北端实墙、旧徽同位；2026-12独立南面雪景证明两徽非同面。'
 col['范围']='东墙上檐z31.72–44.45，及北端z28.70以上浅石实墙；中下部既有换新、南徽、屋面原凸体不改。轴距/出挑名义模型尺度，不是实测。'
 for n in FULL+UPPER:
  o=scene.objects[PREFIX+n];ids=mask_ids(o);assert ids
  prior=[(m.name,m.type)for m in o.modifiers]
  vg=o.vertex_groups.new(name=MASK);vg.add(ids,1,'REPLACE');m=o.modifiers.new(MASK,'MASK');m.vertex_group=vg.name;m.invert_vertex_group=True;o.modifiers.move(len(o.modifiers)-1,0)
  assert [(m.name,m.type)for m in o.modifiers if m.name!=MASK]==prior
 b=Batches(col);phi=math.atan2(v.y,v.x)
 def box(n,k,a,d,z0,z1,n0,n1):
  assert d>a and z1>z0 and n1>n0
  p=c+u*(WIDTH+(n0+n1)/2)+v*(END_D-(a+d)/2)+Vector((0,0,(z0+z1)/2))
  b.box('逸夫东顶 · '+n,mats[k],*p,d-a,n1-n0,z1-z0,phi)
 # Front grey stone physically defines independent window reveals.
 holes=list(WINDOWS)+[BAY];cuts=sorted({LINTEL+.24,ROOF}|{z for _,_,p,q in holes for z in (p,q)})
 for lo,hi in zip(cuts,cuts[1:]):
  x=0.
  for a,d in sorted([(a,d)for a,d,p,q in holes if p<(lo+hi)/2<q]+[(END,END)]):
   assert a>=x-1e-5
   if a>x+1e-5:box('实景灰板檐带','grey',x,a,lo,hi,.71,FACE)
   x=d
 for i,(a,d,p,q)in enumerate(WINDOWS,1):
  box(f'独立窄窗玻璃{i:02d}','glass',a+.04,d-.04,p+.045,q-.045,.93,.99)
  for l,h in ((a,a+.052),(d-.052,d)):box('窄窗竖框','trim',l,h,p,q,.99,1.075)
  for z0,z1 in ((p,p+.052),(q-.052,q),(p+.50*(q-p)-.024,p+.50*(q-p)+.024)):
   box('窄窗横框','trim',a+.052,d-.052,z0,z1,.99,1.080)
  box('窄窗实体窗沿','light',a,d,p-.035,p,.97,1.19)
 a,d,p,q=BAY
 box('两排合成大玻璃徽位','glass',a,d,p,q,.88,.94)
 for i in range(8):
  x=a+.035+(d-a-.07)*i/7;box('徽位独立竖框','trim',x-.035,x+.035,p,q,.94,1.035)
 for lo,hi in ((p,p+.060),(q-.060,q),(39.56,39.62)):box('徽位横框','trim',a+.07,d-.07,lo,hi,.94,1.035)
 # Preserve proven original dark waist below; trim its projecting soffit to the
 # gray section while the north blank pale abutment spans the full height.
 box('实景灰檐底','soff',0.,END,LINTEL-.06,LINTEL+.26,-2.955,1.375)
 box('北端连续无窗浅石墙','pale',END,END_D,FRONT,ROOF,-.54,.035)
 box('灰檐北侧实心转折','grey',END-.045,END,LINTEL+.24,ROOF,.035,FACE)
 # Meet the original south cap projection at the SE convex corner, without
 # moving its wall or existing south emblem, and close the top edge.
 box('东南真实凸角收边','grey',-1.37,0.,LINTEL+.24,ROOF,0.,FACE)
 box('东南灰檐底收口','soff',-1.37,0.,LINTEL-.06,LINTEL+.26,0.,FACE)
 box('东檐连续顶部盖条','roof',-1.37,END,ROOF-.026,ROOF+.07,.08,FACE)
 box('北端浅石压顶','light',END,END_D,ROOF-.026,ROOF+.07,-.31,.08)
 native=b.flush()
 for o in native:o.data.transform(r.matrix_world.inverted());o.parent=r;o[MARK]=True
 # Same verified standard crest geometry as existing southern shield, separate
 # location based on dated eastern face. No raster/photo asset.
 center=c+u*(WIDTH+1.05)+v*(END_D-BADGE_CENTER)+Vector((0,0,BADGE_Z));up=Vector((0,0,1));pose=Matrix((-v,up,u)).transposed().to_4x4();pose.translation=center
 face_pose=pose@Matrix.Translation((0,0,.38));ink,paper=add_crest(col,'逸夫东顶 · 新版独立盾徽',face_pose,BADGE_WIDTH,mats['blue'],mats['paper'],layer_gap=.000035)
 rim=ink.copy();rim.data=ink.data.copy();rim.name='逸夫东顶 · 单独银徽缘';rim.data.name=rim.name;rim.data.materials.clear();rim.data.materials.append(mats['silver']);col.objects.link(rim)
 for co in rim.data.vertices:co.co.x*=1.01;co.co.y*=1.01
 rim.matrix_world=pose@Matrix.Translation((0,0,.366))
 globe=circle(col,'逸夫东顶 · 白色地球面',mats['paper'],pose,.00022*BADGE_WIDTH,-.02709*BADGE_WIDTH,.3185*BADGE_WIDTH,.354,.008)
 bpy.context.view_layer.update()
 for o in (ink,paper,rim,globe):
  w=o.matrix_world.copy();o.parent=r;o.matrix_parent_inverse=r.matrix_world.inverted();o.matrix_world=w;o[MARK]=True
  # Native editable vector prints remain planar, as in the official existing south crest.
  o['独立东徽']=True
 bpy.context.view_layer.update();return check_yifu_east_cap_2027(scene,layers)

def check_yifu_east_cap_2027(scene,layers):
 r,c,u,v=basis(scene,layers);col=bpy.data.collections[COL];obs=list(col.objects);assert len(WINDOWS)==43 and all(o.parent==r and o.type=='MESH'and o.get(MARK)for o in obs)
 for n in FULL+UPPER:
  o=scene.objects[PREFIX+n];vg=o.vertex_groups[MASK];ids=mask_ids(o)
  assert [x.index for x in o.data.vertices if any(g.group==vg.index and g.weight>.99 for g in x.groups)]==ids
  assert o.modifiers[MASK].invert_vertex_group and o.modifiers[MASK].show_viewport
 nclosed=0
 for o in obs:
  if o.get('独立东徽'):continue
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges)and bm.calc_volume(signed=True)>0,o.name;bm.free();nclosed+=1
 dg=bpy.context.evaluated_depsgraph_get();gl=fr=wa=nb=bay=0
 def ray(t,z,word,skip=False):
  p=c+u*(WIDTH+2.5)+v*(END_D-t)+Vector((0,0,z));h,loc,n,i,o,_=scene.ray_cast(dg,p,-u,distance=4)
  assert h and o.get(MARK)and word in o.name,(t,z,word,o and o.name,tuple(loc))
  return (loc-c).dot(u)-WIDTH
 for a,d,p,q in WINDOWS:
  for t in ((a+d)/2-.20,(a+d)/2+.20):
   assert .98<ray(t,p+.71,'独立窄窗玻璃')<1.01;gl+=1
  assert 1.069<ray(a+.026,p+1.19,'窄窗竖框')<1.09;fr+=1
 for t in (1.1,9.5,17.8,27.1,30.75):
  assert 1.36<ray(t,43.55,'实景灰板檐带')<1.38;wa+=1
 for t in (31.7,33.5,35.4,37.8):
  for z in (29.3,32.9,36.7,40.1,43.8):assert .02<ray(t,z,'北端连续无窗浅石墙')<.05;nb+=1
 for t,z in ((1.05,36.50),(7.45,42.68),(1.10,42.69),(7.40,36.49)):
  assert .93<ray(t,z,'两排合成大玻璃徽位')<.95;bay+=1
 center=c+u*(WIDTH+1.43)+v*(END_D-BADGE_CENTER)+Vector((0,0,BADGE_Z));parts=[o for o in obs if '新版独立盾徽' in o.name];assert len(parts)==2
 assert all(o.matrix_world.to_3x3().col[2].normalized().dot(u)>.9999 for o in parts)
 assert all((o.matrix_world.translation-center).length<.002 for o in parts)
 points=[o.matrix_world@co.co-center for o in parts for co in o.data.vertices]
 w=max(p.dot(-v)for p in points)-min(p.dot(-v)for p in points);h=max(p.z for p in points)-min(p.z for p in points);assert abs(w-BADGE_WIDTH)<.015 and 1.015<h/w<1.04
 good=0
 for sx,sz in ((False,False),(False,True),(True,False),(True,True)):
  dest=[]
  for o in parts:
   for p in o.data.polygons:
    q=o.matrix_world@p.center-center
    if (q.dot(-v)>0,q.z>0)==(sx,sz):dest.append((p.area,center+q))
  eye=center+u*22+Vector((0,0,-6))
  for _,d in sorted(dest,key=lambda k:k[0],reverse=True)[:25]:
   vec=d-eye;ok,_,_,_,obj,_=scene.ray_cast(dg,eye,vec.normalized(),distance=vec.length+.03)
   if ok and obj in parts:good+=1;break
 assert good==4,good
 return {'new_meshes':len(obs),'closed_body_meshes':nclosed,'real_slit_windows':len(WINDOWS),'glass_rays':gl,'frame_rays':fr,'cap_rays':wa,'blank_north_rays':nb,'bay_rays':bay,'badge_width':round(w,2),'badge_four_visible_zones':good,'old_masks':len(FULL+UPPER)}
