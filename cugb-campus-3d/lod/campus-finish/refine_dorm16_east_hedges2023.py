"""B028 east side, two photo-confirmed stretches of clipped hedge and narrow bed."""
import bpy,bmesh,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_dorm16_east_south import frame,check as original
from refine_dorm9_se_lower2025 import satellite_overlay
GROUP='学16东面2023 · 两段实见绿篱与草基'
TAG='学16东面2023实见绿篱'
P1='https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/69064699/imgs/mobile_f.jpg'
P2='https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/69066646/imgs/mobile_l.jpg'
P3='https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/69066646/imgs/mobile_f.jpg'
SPANS=((1.2,12.0),(31.,44.1))
GROUND='OSM 校园地表';OLD_HEDGE='分段绿篱（非逐株定位）'; Z=Vector((0,0,1))
def world(scene,s,d,z):
 root,a,u,n,base=frame(scene);return a+s*u+d*n+Z*(base+z)
def axes(scene):
 root,a,u,n,base=frame(scene)
 return lambda s,d,z:a+s*u+d*n+Z*(base+z)
def bvh(o,dg):
 eo=o.evaluated_get(dg);return BVHTree.FromPolygons([eo.matrix_world@v.co for v in eo.data.vertices],[tuple(p.vertices)for p in eo.data.polygons],all_triangles=False)
def bed(scene):
 w=axes(scene);v=[];f=[]
 for lo,hi in SPANS:
  k=len(v);v.extend(w(s,d,z)for z in(-.021,.018)for s,d in((lo-.05,.38),(hi+.05,.38),(hi+.05,1.75),(lo-.05,1.75)))
  f.extend(tuple(k+i for i in q)for q in((0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)))
 return v,f
def hedge(scene):
 w=axes(scene);v=[];f=[]
 for a,b in SPANS:
  # A compact clipped shrub envelope with softly irregular long top,
  # no invented species, stems or planting count.
  k=len(v);nn=math.ceil((b-a)/.18)
  for i in range(nn+1):
   s=a+(b-a)*i/nn;dr=.008*math.sin(i*1.7);dz=.014*math.sin(i*1.66)+.007*math.sin(i*3.2)
   profile=((.54,.013),(.47,.11),(.48,.42+dz),(.56,.51+dz),(.80,.54+dz),(1.13,.52+dz),(1.30,.44+dz),(1.34,.12),(1.24,.013))
   v.extend(w(s,d+dr,z)for d,z in profile)
  n=9
  f.extend((tuple(k+i for i in range(n-1,-1,-1)),tuple(k+nn*n+i for i in range(n))))
  for j in range(nn):
   off=k+j*n
   for i in range(n):f.append((off+i,off+(i+1)%n,off+n+(i+1)%n,off+n+i))
 return v,f
def material(name,colors,scale):
 m=bpy.data.materials.new(GROUP+' · '+name);m.diffuse_color=(*colors[1],1);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;p=n.get('Principled BSDF');p.inputs['Roughness'].default_value=.9
 g=n.new('ShaderNodeNewGeometry');t=n.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=scale;t.inputs['Detail'].default_value=3
 l.new(g.outputs['Position'],t.inputs['Vector']);r=n.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.22;r.color_ramp.elements[0].color=(*colors[0],1);r.color_ramp.elements[1].position=.77;r.color_ramp.elements[1].color=(*colors[2],1);r.color_ramp.elements.new(.5).color=(*colors[1],1)
 l.new(t.outputs['Fac'],r.inputs[0]);l.new(r.outputs[0],p.inputs['Base Color']);b=n.new('ShaderNodeBump');b.inputs['Strength'].default_value=.24;b.inputs['Distance'].default_value=.026;l.new(t.outputs['Fac'],b.inputs['Height']);l.new(b.outputs['Normal'],p.inputs['Normal']);return m
def pre(scene):
 original(scene);dg=bpy.context.evaluated_depsgraph_get();ground=bvh(scene.objects[GROUND],dg);old=bvh(scene.objects[OLD_HEDGE],dg);w=axes(scene);count=0
 for a,b in SPANS:
  for i in range(9):
   s=a+(b-a)*(i+.5)/9
   for d in (.42,.65,.95,1.28,1.7):
    p=ground.ray_cast(w(s,d,.8),-Z,1)[0];assert p is not None and abs(p.z+.02)<.001
    assert old.ray_cast(w(s,d,.8),-Z,1)[0] is None
    count+=2
 return count
def apply(scene):
 assert not bpy.data.collections.get(GROUP);pre(scene);c=bpy.data.collections.new(GROUP);scene.collection.children.link(c);c['来源']=P1+' ; '+P2+' ; '+P3;c['范围']='南端靠角及已见中段窄竖窗墙轴旁，两段低修剪绿篱；近处草基估配，非测绘或树种调查。车辆遮住的中段及低栅不建。'
 for fn,label,cols,scale in ((bed,'近墙两段草基',((.065,.13,.04),(.13,.23,.08),(.20,.30,.12)),34),(hedge,'两段修剪冠体',((.025,.065,.025),(.064,.13,.046),(.12,.21,.075)),22)):
  v,f=fn(scene);m=bpy.data.meshes.new(GROUP+' · '+label);m.from_pydata(v,[],f);m.update()
  bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(m);bm.free()
  o=bpy.data.objects.new(m.name,m);c.objects.link(o);o[TAG]=label;m.materials.append(material(label,cols,scale))
 bpy.context.view_layer.update();return check(scene)
def check(scene):
 old_rays=pre(scene);c=scene.collection.children[GROUP];assert len(c.objects)==2
 obs=[next(o for o in c.objects if o.get(TAG)==l)for l in ('近墙两段草基','两段修剪冠体')]
 dg=bpy.context.evaluated_depsgraph_get();trees=[];bounds=[]
 for o,fn in zip(obs,(bed,hedge)):
  v,f=fn(scene);assert o.type=='MESH' and not o.hide_render and not o.hide_viewport and len(o.data.vertices)==len(v) and all((o.matrix_world@p.co-q).length<.00008 for p,q in zip(o.data.vertices,v))
  bm=bmesh.new();bm.from_mesh(o.data)
  try:assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0
  finally:bm.free()
  trees.append(bvh(o,dg));bounds+=v
 w=axes(scene);tr0,tr1=trees;r=0
 for a,b in SPANS:
  for i in range(11):
   s=a+(b-a)*(i+.5)/11
   for d in (.42,.8,1.25,1.70):
    p=tr0.ray_cast(w(s,d,.9),-Z,1)[0];assert p is not None and abs(p.z-.018)<.002;r+=1
   for d in (.65,.80,1.13):
    p=tr1.ray_cast(w(s,d,.9),-Z,1)[0];assert p is not None and .46<p.z<.57;r+=1
   for d in (.35,1.48):
    assert tr1.ray_cast(w(s,d,.9),-Z,1)[0]is None;r+=1
   p=tr1.ray_cast(w(s,.85,-.1),Z,.9)[0];assert p is not None and abs(p.z-.013)<.002;r+=1
 for s in (0.3,13,18,25,29,45):
  for t in trees:assert t.ray_cast(w(s,.85,.9),-Z,1)[0] is None;r+=1
 lo=[min(p[i] for p in bounds)for i in range(3)];hi=[max(p[i] for p in bounds)for i in range(3)];nc=0
 for old in scene.objects:
  if old in obs or old.type!='MESH' or old.hide_render or old.hide_viewport:continue
  bb=[old.matrix_world@Vector(v) for v in old.bound_box]
  if any(max(p[i] for p in bb)<lo[i]-1e-4 or min(p[i] for p in bb)>hi[i]+1e-4 for i in range(3)):continue
  if old.name=='S2B_50TMK_20260923_0_L2A' and satellite_overlay(old):continue
  t=bvh(old,dg);p,q=[x.overlap(t)for x in trees]
  if old.name==GROUND:assert p and not q
  else:assert not p and not q,(old.name,len(p),len(q))
  nc+=1
 return {'new_meshes':2,'hedge_segments':2,'total_hedge_length_m':round(sum(b-a for a,b in SPANS),2),'old_ground_and_existing_hedge_rays':old_rays,'new_ground_hedge_clearance_rays':r,'local_bvh_neighbor_checks':nc,'uncertain_low_fence_and_middle_omitted':True}
