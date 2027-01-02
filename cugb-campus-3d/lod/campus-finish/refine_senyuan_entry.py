"""Senyuan south-east fixed raised stone landing and brick entry; exact local reversible curb/hedge correction."""
import bpy,bmesh,math,json,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_senyuan_south_curb import NAME as OLD_CURB,COL as OLD_GROUP,geometry as curb_geometry,probes as curb_probes,check as old_curb,HALF,BOT,TOP as CURBTOP,sig
from refine_senyuan_dili import check as old_dili
from refine_senyuan_sign_bench import check as old_sign_bench
from refine_teach4_north_road_surface import ROAD,road_borders,check as old_road
from leiyuan_north_walk import mat
from refine_dorm9_se_lower2025 import satellite_overlay
COL='森园 · 东南石坪和缓坡园路入口'
GROUND='小花园 · 原边界草皮';HEDGE='分段绿篱（非逐株定位）'
MASK=(96,97,98,99,100);ATTR='cugb_keep_senyuan_entry';OLD_NODES='森园入口 · 原绿篱节点组'
TAG='森园入口 · 精确开口原点号'
A=Vector((300.958,171.091,0));E=Vector((41.565,.516,0)).normalized();N=Vector((-E.y,E.x,0));Z=Vector((0,0,1))
LO,SEP,HI=22.72,27.85,30.96;END=7.5;WEST_END=20.55;SEP_END=25.50;EAST_END=28.80;RAMP_END=1.60
ROADZ=.0528;FLOOR=.105
SRC='校方012/63820731/b 与013/63820732/r,b 同位硬铺入口及实际石缘断端；2025/26 Wayback 影像相对位置；视觉尺度估配，非测绘。'
def xy(u,v,z=0):return A+E*u+N*v+Z*z
def uv(p):return ((p-A).dot(E),(p-A).dot(N))
def interp(a,b,v):return a+(b-a)*v/END
def coord_ring(poly,z):return [xy(u,v,z) for u,v in poly]
def plat_poly():return ((interp(LO,WEST_END,.071),.071),(interp(SEP,SEP_END,.071),.071),(SEP_END,END),(WEST_END,END))
def brick_poly():return ((interp(SEP,SEP_END,RAMP_END),RAMP_END),(interp(HI,EAST_END,RAMP_END),RAMP_END),(EAST_END,END),(SEP_END,END))
def approach(scene,u):
 p=xy(u,0);p.y=road_borders(scene.objects[ROAD],p.x)[1];p.z=ROADZ;return p
def ramp_sections(scene):
 return [(approach(scene,SEP),approach(scene,HI)),(xy(SEP,0,.072),xy(HI,0,.072)),(xy(interp(SEP,SEP_END,RAMP_END),RAMP_END,FLOOR),xy(interp(HI,EAST_END,RAMP_END),RAMP_END,FLOOR))]
def ramp_solid(c,scene,ma):
 rows=ramp_sections(scene);vs=[];fs=[]
 for a,b in rows:vs.extend((Vector((a.x,a.y,-.032)),Vector((b.x,b.y,-.032)),b,a))
 for i in range(len(rows)-1):
  k=4*i
  for j in range(4):fs.append((k+j,k+(j+1)%4,k+4+(j+1)%4,k+4+j))
 fs.extend([(3,2,1,0),(8,9,10,11)])
 return mesh(c,'森园入口 · 东侧平缓接道',vs,fs,ma)
def mesh(c,name,verts,faces,ma):
 me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update();o=bpy.data.objects.new(name,me);c.objects.link(o);me.materials.append(ma)
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free();return o
def prism(c,name,top,low,ma):
 n=len(top);bottom=[Vector((p.x,p.y,low)) for p in top]
 return mesh(c,name,bottom+top,[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],ma)
def stone_mat(name,width,height,dark):
 m=mat(name,(.41,.42,.40) if not dark else (.29,.30,.29));t=m.node_tree;n=t.nodes;l=t.links
 g=n.new('ShaderNodeNewGeometry');brick=n.new('ShaderNodeTexBrick');brick.inputs['Scale'].default_value=1.;brick.inputs['Brick Width'].default_value=width;brick.inputs['Row Height'].default_value=height;brick.inputs['Mortar Size'].default_value=.003;brick.inputs['Mortar Smooth'].default_value=.001
 brick.inputs['Color1'].default_value=(.38,.39,.37,1) if not dark else (.23,.245,.24,1);brick.inputs['Color2'].default_value=(.48,.49,.46,1) if not dark else (.33,.345,.33,1);brick.inputs['Mortar'].default_value=(.20,.21,.20,1)
 u=n.new('ShaderNodeVectorMath');u.operation='DOT_PRODUCT';l.new(g.outputs['Position'],u.inputs[0]);u.inputs[1].default_value=E
 v=n.new('ShaderNodeVectorMath');v.operation='DOT_PRODUCT';l.new(g.outputs['Position'],v.inputs[0]);v.inputs[1].default_value=N
 comb=n.new('ShaderNodeCombineXYZ');l.new(u.outputs['Value'],comb.inputs['X']);l.new(v.outputs['Value'],comb.inputs['Y']);l.new(comb.outputs[0],brick.inputs['Vector']);l.new(brick.outputs['Color'],n.get('Principled BSDF').inputs['Base Color'])
 bump=n.new('ShaderNodeBump');bump.invert=True;bump.inputs['Strength'].default_value=.25;bump.inputs['Distance'].default_value=.0018;l.new(brick.outputs['Fac'],bump.inputs['Height']);l.new(bump.outputs['Normal'],n.get('Principled BSDF').inputs['Normal'])
 return m
def instances(scene):
 o=scene.objects[HEDGE];d=bpy.context.evaluated_depsgraph_get();raw={tuple(round(x,5) for x in o.matrix_world@p.co):p.index for p in o.data.vertices};out={}
 for i in d.object_instances:
  if not i.is_instance or not i.parent or i.parent.original!=o:continue
  key=tuple(round(x,5) for x in i.matrix_world.translation);assert key in raw,key
  idx=raw[key];assert idx not in out
  out[idx]=(i.object.original.name,tuple(round(x,7) for r in i.matrix_world for x in r))
 return out
def digest(a):return hashlib.sha256(repr(sorted(a.items())).encode()).hexdigest()
def mask_hedge(scene,c):
 o=scene.objects[HEDGE];before=instances(scene);assert all(i in before for i in MASK) and len(o.data.vertices)==434
 assert ATTR not in o.data.attributes and set(MASK).isdisjoint(o.get('磊园北口遮罩原点号',[]))
 for i in MASK:
  p=o.matrix_world@o.data.vertices[i].co;u,v=uv(p);assert LO-.1<u<HI and .92<v<1.04
 grp=o.modifiers['可编辑叶簇实例'];old=grp.node_group;old.use_fake_user=True;g=old.copy();g.name='森园入口 · 精确无绿篱入口';grp.node_group=g
 attr=o.data.attributes.new(ATTR,'BOOLEAN','POINT');attr.data.foreach_set('value',[i not in MASK for i in range(len(o.data.vertices))])
 spr,=[n for n in g.nodes if n.bl_idname=='GeometryNodeInstanceOnPoints'];assert spr.inputs['Selection'].is_linked
 prev=spr.inputs['Selection'].links[0].from_socket;node=g.nodes.new('GeometryNodeInputNamedAttribute');node.data_type='BOOLEAN';node.inputs['Name'].default_value=ATTR;node.label='森园入口照片证明无绿篱，仅五点停显'
 gate=g.nodes.new('FunctionNodeBooleanMath');gate.operation='AND';gate.label='原晶园选择与森园入口相与';g.links.new(prev,gate.inputs[0]);g.links.new(node.outputs['Attribute'],gate.inputs[1]);g.links.new(gate.outputs[0],spr.inputs['Selection'])
 o[TAG]=list(MASK);o[OLD_NODES]=old.name;c['原实际绿篱变换签名']=digest(before)
 bpy.context.view_layer.update();after=instances(scene);assert after=={k:v for k,v in before.items() if k not in MASK}
 c['当前实际绿篱变换签名']=digest(after);c['原绿篱实例数']=len(before);c['当前绿篱实例数']=len(after)
def curb_piece(c,label,sides,mat0):
 vs=[];fs=[]
 for a,b in sides:vs.extend([(a.x,a.y,BOT),(b.x,b.y,BOT),(b.x,b.y,CURBTOP),(a.x,a.y,CURBTOP)])
 for i in range(len(sides)-1):
  for j in range(4):fs.append((4*i+j,4*i+(j+1)%4,4*(i+1)+(j+1)%4,4*(i+1)+j))
 fs.extend([(3,2,1,0),tuple(4*(len(sides)-1)+j for j in range(4))])
 return mesh(c,label,vs,fs,mat0)
def new_curb(scene,c):
 o=scene.objects[OLD_CURB];centers,sides=curb_geometry(scene);k=max(range(len(centers)-1),key=lambda i:(centers[i+1]-centers[i]).length)
 assert (centers[k+1]-centers[k]).length>30
 # Use interpolation on the actual original curb centerline, preserving its
 # exact original ring cross sections on both sides rather than re-fitting.
 at,bt=centers[k:k+2];d=(bt-at).normalized()
 def side(u):
  q=at+d*((u-uv(at)[0])/d.dot(E));n=Vector((-d.y,d.x,0));return (q-n*HALF,q+n*HALF)
 left=curb_piece(c,'森园入口 · 原石缘西段',sides[:k+1]+[side(SEP)],o.data.materials[0])
 right=curb_piece(c,'森园入口 · 原石缘东段',[side(HI)]+sides[k+1:],o.data.materials[0])
 c['原石缘签名']=sig(o);c['原石缘显隐']=[o.hide_render,o.hide_viewport,o.hide_get()]
 o.hide_render=True;o.hide_set(True);o['森园入口历史石缘']=True
 return left,right
def apply(scene):
 assert COL not in bpy.data.collections
 old_curb(scene);old_dili(scene);old_sign_bench(scene);old_road(scene)
 c=bpy.data.collections.new(COL);scene.collection.children.link(c);c['来源']=SRC
 c['限定']='只局部可证入口7.5m深；不补未知内园路，不挪原树；全原草皮/路/绿篱点/原路缘归档保留。'
 c['原草皮签名']=sig(scene.objects[GROUND]);c['原路网格签名']=sig(scene.objects[ROAD]);c['原树干签名']=sig(scene.objects['自然分枝树干']);c['原绿篱源网格']=sig(scene.objects[HEDGE])
 mask_hedge(scene,c);new_curb(scene,c)
 pale=stone_mat('森园入口 · 浅石大板',.62,.33,False);dark=stone_mat('森园入口 · 深灰短砖错缝',.23,.115,True)
 prism(c,'森园入口 · 西侧连续大石坪',coord_ring(plat_poly(),FLOOR),.016,pale)
 prism(c,'森园入口 · 东侧连续深灰砖道',coord_ring(brick_poly(),FLOOR),.016,dark)
 # A conservative real seam with the existing road's exact north edge.
 prism(c,'森园入口 · 西侧石缘外补齐铺道',[approach(scene,LO),approach(scene,SEP),xy(SEP,-.070,ROADZ),xy(LO,-.070,ROADZ)],-.031,pale)
 w=interp(SEP,SEP_END,RAMP_END);e=interp(HI,EAST_END,RAMP_END)
 ramp_solid(c,scene,dark)
 # The photographed east flowerbed has a short fixed inner stone edge.
 p=xy(interp(HI,EAST_END,.23),.23);q=xy(EAST_END,END);d=(q-p).normalized();v=Vector((d.y,-d.x,0))
 # edge outside the paved aisle, don't draw unobserved continuation
 prism(c,'森园入口 · 东花床短回石缘',[p+v*.025+Z*.14,p+v*.135+Z*.14,q+v*.135+Z*.14,q+v*.025+Z*.14],-.02,scene.objects[OLD_CURB].data.materials[0])
 bpy.context.view_layer.update();return check(scene)
def ray(s,p,z=1.5):
 return s.ray_cast(bpy.context.evaluated_depsgraph_get(),Vector((p.x,p.y,z)),-Z,distance=2)
def by(c,word):o,=[o for o in c.objects if word in o.name];return o
def current_rays(scene,c):
 west=by(c,'原石缘西段');east=by(c,'原石缘东段');ramp=by(c,'东侧平缓');plate=by(c,'西侧连续');brick=by(c,'东侧连续');ext=by(c,'外补齐')
 counts={'preserved_curb':0,'gap':0,'surface':0,'road_seam':0,'edge':0}
 for q,n in curb_probes(scene):
  u,v=uv(q)
  if SEP+.04<u<HI-.04 and abs(v)<.05:
   ok,p,_,_,o,_=ray(scene,q);assert ok and o==ramp and p.z<CURBTOP-.003,(u,o.name,p.z)
   counts['gap']+=1
  elif abs(u-SEP)<.05 or abs(u-HI)<.05:continue
  else:
   for t in (-.034,0,.034):
    ok,p,_,_,o,_=ray(scene,q+n*t);assert ok and o in (west,east) and abs(p.z-CURBTOP)<.0002,(u,v,o.name,p.z);counts['preserved_curb']+=1
 for a,b,v0,v1,obj in ((LO,SEP,.14,END-.1,plate),(SEP,HI,RAMP_END+.08,END-.1,brick)):
  for i in range(17):
   v=v0+(v1-v0)*(i+.5)/17
   low=interp(a,WEST_END if obj==plate else SEP_END,v);high=interp(b,SEP_END if obj==plate else EAST_END,v)
   for j in range(9):
    p=xy(low+(high-low)*(j+.5)/9,v);ok,q,_,_,o,_=ray(scene,p)
    assert ok and o==obj and abs(q.z-FLOOR)<.0003,(u,v,o.name,q.z);counts['surface']+=1
 # sample ramp plan between same exact road boundary and inner brick seam
 for row0,row1 in zip(ramp_sections(scene),ramp_sections(scene)[1:]):
  for i in range(11):
   f=(i+.5)/11;p0=row0[0].lerp(row0[1],f);p1=row1[0].lerp(row1[1],f)
   for t in (.07,.24,.5,.76,.92):
    p=p0.lerp(p1,t);ok,q,_,_,o,_=ray(scene,p);assert ok and o==ramp and abs(q.z-p.z)<.0015,(o.name,q.z,p.z);counts['surface']+=1
 for left,right,obj in ((LO,SEP,ext),(SEP,HI,ramp)):
  for i in range(8):
   f=(i+.5)/8;u=left+(right-left)*f;p=approach(scene,u)
   # outside original road remains original road and exact elevation.
   for dy,target in ((-.023,scene.objects[ROAD]),(.032,obj)):
    ok,q,_,_,o,_=ray(scene,p+Vector((0,dy,0)));assert ok and o==target,(u,dy,o.name if ok else None)
    counts['road_seam']+=1
 edge=by(c,'东花床短回')
 p=xy(interp(HI,EAST_END,.23),.23);q=xy(EAST_END,END);dr=(q-p).normalized();v=Vector((dr.y,-dr.x,0))
 for i in range(24):
  a=p.lerp(q,(i+.5)/24)+v*.08;ok,hit,_,_,o,_=ray(scene,a);assert ok and o==edge and abs(hit.z-.14)<.0002;counts['edge']+=1
 assert counts['preserved_curb']>760 and counts['gap']>=14
 return counts
def physical_clearance(scene,c):
 # Actual mesh + evaluated instance footprints. Test full occupied X/Y
 # projection of each potential obstruction, not just centerline probes.
 def overlaps(a,b):return not any(a[1][i]<b[0][i]-.001 or b[1][i]<a[0][i]-.001 for i in range(3))
 def bb(vs):return tuple(min(v[i] for v in vs) for i in range(3)),tuple(max(v[i] for v in vs) for i in range(3))
 # Cross-section bounding volume of the unobstructed walk above its newly
 # supported top, inset slightly to preserve the physically adjacent stone rim.
 def volume(poly):
  points=[xy(u,v) for u,v in poly];center=sum(points,Vector())/len(points);points=[p.lerp(center,.018) for p in points];n=len(points)
  verts=[Vector((p.x,p.y,h)) for h in (.115,1.75) for p in points]
  faces=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
  return bb(verts),BVHTree.FromPolygons(verts,faces)
 volumes=[volume(plat_poly()),volume(brick_poly()),volume(((SEP,0),(HI,0),(interp(HI,EAST_END,RAMP_END),RAMP_END),(interp(SEP,SEP_END,RAMP_END),RAMP_END)))]
 dg=bpy.context.evaluated_depsgraph_get();checked=0;hedges=0
 def examine(label,vs,fs):
  if not vs or not fs:return False
  b=bb(vs);possible=[tree for box,tree in volumes if overlaps(box,b)]
  if not possible:return False
  t=BVHTree.FromPolygons(vs,fs)
  # Mesh surface intersection may miss a small wholly contained obstacle.
  # Test candidate vertices against volume via vertical lower/upper faces.
  for tree in possible:
   assert not tree.overlap(t),label
   for p in vs:
    if .115<p.z<1.75:
     bot=tree.ray_cast(p,-Z,2)[0];top=tree.ray_cast(p,Z,2)[0]
     assert bot is None or top is None,(label,tuple(p))
  return True
 # Exclude only the exact published nonphysical Sentinel plane, and only
 # after the shared validator has confirmed its original metadata, dimensions,
 # altitude and transparent material. Other physical obstructions remain tested.
 sat=scene.objects.get('S2B_50TMK_20260923_0_L2A')
 if sat is not None:assert satellite_overlay(sat)
 for o in scene.objects:
  if o==sat or o.type!='MESH' or o.hide_render or o.hide_get() or o.name in (GROUND,'小花园','OSM 校园地表',ROAD,HEDGE,OLD_CURB) or o in c.objects[:] or '卫星' in o.name or o.get('非实物参考'):continue
  corners=[o.matrix_world@Vector(p) for p in o.bound_box]
  if not any(overlaps(box,bb(corners)) for box,_ in volumes):continue
  ev=o.evaluated_get(dg);m=ev.to_mesh()
  try:
   checked+=bool(examine(o.name,[ev.matrix_world@v.co for v in m.vertices],[tuple(p.vertices) for p in m.polygons]))
  finally:ev.to_mesh_clear()
 h=scene.objects[HEDGE]
 for i in dg.object_instances:
  if not i.is_instance or not i.parent or i.parent.original!=h:continue
  u,v=uv(i.matrix_world.translation)
  if not (18<u<34 and -1<v<10):continue
  hedges+=1;m=i.object.data;checked+=bool(examine('实际原绿篱实例',[i.matrix_world@v.co for v in m.vertices],[tuple(p.vertices) for p in m.polygons]))
 return {'checked_actual_near_obstacles':checked,'neighbor_hedge_instances':hedges}
def check(scene):
 c=bpy.data.collections[COL];assert len(c.objects)==7
 for name,key in ((OLD_CURB,'原石缘签名'),(GROUND,'原草皮签名'),(ROAD,'原路网格签名'),('自然分枝树干','原树干签名'),(HEDGE,'原绿篱源网格')):
  assert sig(scene.objects[name])==c[key],name
 for o in c.objects:
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0,o.name;bm.free()
 old=scene.objects[OLD_CURB];h=scene.objects[HEDGE];mod=h.modifiers['可编辑叶簇实例'];g=mod.node_group;arch=bpy.data.node_groups[h[OLD_NODES]]
 assert old.hide_render and old.hide_get() and list(h[TAG])==list(MASK) and all(a.value==(i not in MASK) for i,a in enumerate(h.data.attributes[ATTR].data))
 current=instances(scene);assert digest(current)==c['当前实际绿篱变换签名']
 # Keep historic raw arch checked against old geometry and old scene state.
 try:
  for o in c.objects:o.hide_render=True;o.hide_set(True)
  old.hide_render=False;old.hide_set(False);mod.node_group=arch;bpy.context.view_layer.update()
  before=instances(scene)
  assert digest(before)==c['原实际绿篱变换签名'] and current=={k:v for k,v in before.items() if k not in MASK}
  history=old_curb(scene)
 finally:
  for o in c.objects:o.hide_render=False;o.hide_set(False)
  old.hide_render=True;old.hide_set(True);mod.node_group=g;bpy.context.view_layer.update()
 now=current_rays(scene,c);clear=physical_clearance(scene,c)
 # Current, not historical, checks for the original unrelated paving and 27 objects.
 prior=old_sign_bench(scene);dili=old_dili(scene);road=old_road(scene)
 return {'new_closed_meshes':len(c.objects),'current_actual_rays':now,'clear_walk':clear,'prior_curb_historical_probes':history,'masked_exact_hedge_ids':list(MASK),'old_hedge_instances':len(before),'current_hedge_instances':len(current),'unchanged_remaining_instance_matrices':len(current),'prior_sign_bench':prior,'prior_dili':dili,'unchanged_road_checks':road}
