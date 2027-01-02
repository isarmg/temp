"""Only the two low posts photographed at the B026 east-side entrance grass edge."""
import bpy,bmesh
from mathutils import Vector
from refine_dorm15_east_entry_walk083 import _world,bvh,GRASS,dmax
from refine_dorm9_se_lower2025 import satellite_overlay
GROUP='学15东门083 · 草沿两具矮灯'; TAG='学15东门083双灯'
P1='https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820802/imgs/mobile_r.jpg'
P2='https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820803/imgs/mobile_b.jpg'
# Photo-derived rough along-edge positions. The actual curb bends slightly; inset 0.45m.
AXES=(10.8,22.8)
def axes(s):return dmax(s)-.45
def grade(scene,s):
 dg=bpy.context.evaluated_depsgraph_get();g=bvh(scene.objects[GRASS],dg)
 vals=[]
 for ds,dd in ((0,0),(-.07,-.07),(-.07,.07),(.07,-.07),(.07,.07)):
  q=g.ray_cast(_world(s+ds,axes(s)+dd,.25),Vector((0,0,-1)),.5)[0]
  assert q is not None and .015<q.z<.075,(s,ds,dd,q)
  vals.append(q.z)
 assert max(vals)-min(vals)<.012,vals
 return min(vals)-.003
def geom(s,z):
 d=axes(s);vs=[];fs=[];panels=[]
 for h,w in ((0,.085),(.28,.085),(.51,.085),(.55,.09),(.58,.054)):
  vs.extend(_world(s+u,d+v,z+h) for u,v in ((-w,-w),(w,-w),(w,w),(-w,w)))
 fs.append((3,2,1,0))
 for k in range(4):
  for i in range(4):
   j=(i+1)%4
   f=(4*k+i,4*k+j,4*(k+1)+j,4*(k+1)+i)
   if k==1 and i==2:
    ix=len(vs);vs.extend(_world(s+u,d+.081,z+h) for u,h in ((.059,.300),(-.059,.300),(-.059,.49),(.059,.49)))
    for a in range(4):fs.append((f[a],f[(a+1)%4],ix+(a+1)%4,ix+a))
    panels.append(len(fs));fs.append(tuple(range(ix,ix+4)))
   else:fs.append(f)
 fs.append((16,17,18,19))
 return vs,fs,panels
def mat(name,col):
 m=bpy.data.materials.new(GROUP+' · '+name);m.diffuse_color=(*col,1);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*col,1);p.inputs['Roughness'].default_value=.68;return m
def apply(scene):
 assert not bpy.data.collections.get(GROUP)
 c=bpy.data.collections.new(GROUP);scene.collection.children.link(c)
 c['来源']=P1+' ; '+P2;c['范围']='仅门两侧实见方柱矮灯；灯位沿原草边按双机位影像粗配，间距及外形尺寸非实测；不增其他灯、不推断通电。'
 dark=mat('深灰柱体',(.055,.060,.058));glass=mat('朝步道一面暗灰灯窗',(.24,.26,.25))
 for s,side in zip(AXES,('北','南')):
  v,f,idx=geom(s,grade(scene,s));m=bpy.data.meshes.new(GROUP+' · '+side);m.from_pydata(v,[],f);m.update();o=bpy.data.objects.new(m.name,m);c.objects.link(o);o[TAG]=True;o['门侧']=side;m.materials.append(dark);m.materials.append(glass)
  for i in idx:m.polygons[i].material_index=1
 bpy.context.view_layer.update();return check(scene)
def check(scene):
 c=scene.collection.children[GROUP];assert len(c.objects)==2;dg=bpy.context.evaluated_depsgraph_get();count=overlay=0
 for s,side in zip(AXES,('北','南')):
  o=next(x for x in c.objects if x.get('门侧')==side);assert o[TAG] and not o.hide_render and not o.hide_viewport and not o.parent
  v,f,idx=geom(s,grade(scene,s));assert len(o.data.vertices)==len(v) and len(o.data.polygons)==len(f) and all((o.matrix_world@x.co-y).length<.00005 for x,y in zip(o.data.vertices,v))
  assert [p.index for p in o.data.polygons if p.material_index==1]==idx
  bm=bmesh.new();bm.from_mesh(o.data)
  try:assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>.01
  finally:bm.free()
  t=bvh(o,dg);lo=[min(q[i] for q in v) for i in range(3)];hi=[max(q[i] for q in v) for i in range(3)]
  for old in scene.objects:
   if old==o or old.type!='MESH' or old.hide_render or old.hide_viewport:continue
   bb=[old.matrix_world@Vector(q) for q in old.bound_box]
   if any(max(q[i] for q in bb)<lo[i]-.001 or min(q[i] for q in bb)>hi[i]+.001 for i in range(3)):continue
   if old.name=='S2B_50TMK_20260923_0_L2A' and satellite_overlay(old):overlay+=1;continue
   overlap=t.overlap(bvh(old,dg))
   if old.name==GRASS:assert overlap,(old.name,'expected embedded lamp base')
   else:assert not overlap,(o.name,old.name,len(overlap))
   count+=1
 return {'two_closed_lamp_meshes':2,'estimated_spacing_m':12.0,'support_rays':10,'local_bvh_neighbor_checks':count,'certified_reference_overlay':overlay}
