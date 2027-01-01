"""Photo-anchored ridge limestone display on the *north* entry lawn; not a surveyed replica."""
import bpy,bmesh,math,random
from mathutils import Vector
COL='东门内北绿岛 · 近门沟纹观赏石'
NAME='东门北绿岛 · 灰白沟纹景石'
GROUND='校门内绿岛 · 1'
CENTER=(504.7,34.1)
SOURCE='校方学院路全景061/r、033/l对应北弧翼；2026-04-18校方科普活动原图201724477t4n.jpg见同一北绿岛沟纹景石。位置和尺寸估配。'

def ground(scene,x,y):
 o=scene.objects[GROUND];m=o.matrix_world;iv=m.inverted()
 hit,p,_,_=o.ray_cast(iv@Vector((x,y,2.)),iv.to_3x3()@Vector((0,0,-1)),distance=4.)
 assert hit,(x,y,'outside original northern lawn')
 return (m@p).z

def mat():
 n='东门北观赏石 · 灰白风化沟纹'
 m=bpy.data.materials.get(n)
 if m:return m
 m=bpy.data.materials.new(n);m.diffuse_color=(.51,.50,.46,1);m.use_nodes=True
 ns=m.node_tree.nodes;l=m.node_tree.links;p=ns.get('Principled BSDF');p.inputs['Roughness'].default_value=.93
 tx=ns.new('ShaderNodeTexNoise');tx.inputs['Scale'].default_value=5.4;tx.inputs['Detail'].default_value=5.;tx.inputs['Roughness'].default_value=.72
 coord=ns.new('ShaderNodeTexCoord');l.new(coord.outputs['Object'],tx.inputs['Vector'])
 ramp=ns.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=.24;ramp.color_ramp.elements[0].color=(.18,.18,.16,1);ramp.color_ramp.elements[1].position=.78;ramp.color_ramp.elements[1].color=(.64,.63,.58,1)
 l.new(tx.outputs['Fac'],ramp.inputs[0]);l.new(ramp.outputs[0],p.inputs['Base Color'])
 finer=ns.new('ShaderNodeTexNoise');finer.inputs['Scale'].default_value=74.;finer.inputs['Detail'].default_value=3.;l.new(coord.outputs['Object'],finer.inputs['Vector'])
 bump=ns.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.38;bump.inputs['Distance'].default_value=.040;l.new(finer.outputs['Fac'],bump.inputs['Height']);l.new(bump.outputs[0],p.inputs['Normal'])
 return m

def footprint(scene,precheck=False):
 x,y=CENTER;points=[(x+dx,y+dy) for dx in (-1.48,-.74,0,.74,1.48) for dy in (-.73,0,.73)]
 zs=[ground(scene,a,b) for a,b in points]
 if precheck:
  deps=bpy.context.evaluated_depsgraph_get()
  for (a,b),z in zip(points,zs):
   hit,p,_,_,ob,_=scene.ray_cast(deps,Vector((a,b,z+2)),Vector((0,0,-1)),distance=2.2)
   assert hit and ob.name==GROUND and abs(p.z-z)<.008,(a,b,ob.name if hit else None,'old lawn must be exposed')
 return zs

def apply_east_gate_north_rock(scene,parent):
 if bpy.data.collections.get(COL):return check_east_gate_north_rock(scene)
 footprint(scene,True)
 c=bpy.data.collections.new(COL);parent.children.link(c);c['照片']=SOURCE
 # Long broad base, asymmetric crest toward east, stone-like longitudinal grooves.
 # No holes, detailed cracks, placards, or temporary items claimed from the source.
 x,y=CENTER;z=ground(scene,x,y)-.04;N=96;R=18;rng=random.Random(20270101)
 phi=[rng.uniform(0,math.tau) for i in range(4)];V=[];F=[]
 for j in range(R):
  t=j/R;w=math.sin((t*.84+.12)*math.pi)**.64;w*=1.0-.13*t
  # Several unequal lobes, more vertical rills around lower flanks.
  for i in range(N):
   a=math.tau*i/N;ridge=1+.105*math.sin(5*a+phi[0]+.8*t)+.07*math.cos(9*a-1.2*t+phi[1])+.035*math.sin(17*a+2*t+phi[2]);
   rr=w*ridge;dx=1.52*rr*math.cos(a)+.62*t*t-.055;dy=.73*rr*math.sin(a)-.075*t
   # The photo shows low west flank and high eastern crest, not a symmetrical ellipse.
   zz=t*(1.04+.26*math.cos(a))+.044*math.sin(6*a+2*t)*math.sin(math.pi*t)+.016*math.sin(19*a+2*t+phi[3]);zz=max(0.,zz)
   V.append((x+dx,y+dy,z+zz))
 F.append(tuple(reversed(range(N))))
 for j in range(R-1):
  for i in range(N):
   k=(i+1)%N;p=j*N+i;q=j*N+k;r=(j+1)*N+k;s=(j+1)*N+i
   F.extend(((p,q,r),(p,r,s)) if (i+j)%2 else ((p,q,s),(q,r,s)))
 tip=len(V);V.append((x+.58,y-.06,z+1.36))
 for i in range(N):F.append(((R-1)*N+i,(R-1)*N+(i+1)%N,tip))
 me=bpy.data.meshes.new(NAME);me.from_pydata(V,[],F);me.update();bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
 ob=bpy.data.objects.new(NAME,me);c.objects.link(ob);me.materials.append(mat());ob['照片']=SOURCE;ob['尺寸']='约3.0×1.4×1.36m视觉估配，不称实测、石种或雕刻';
 for p in me.polygons:p.use_smooth=True
 bpy.context.view_layer.update()
 return check_east_gate_north_rock(scene)

def check_east_gate_north_rock(scene):
 c=bpy.data.collections[COL];assert len(c.objects)==1 and c.objects[0].name==NAME
 ob=scene.objects[NAME];bm=bmesh.new();bm.from_mesh(ob.data);assert all(e.is_manifold for e in bm.edges);v=bm.calc_volume(signed=True);assert v>0;bm.free()
 zs=footprint(scene);z=ground(scene,*CENTER);verts=[ob.matrix_world@v.co for v in ob.data.vertices]
 # Test every model footprint vertex on old lawn and the actual contact.
 for p in verts:ground(scene,p.x,p.y)
 assert min(p.z for p in verts)<z and max(p.z for p in verts)>z+1.25
 deps=bpy.context.evaluated_depsgraph_get();visible=0
 for dx in (-.65,0,.65):
  for dy in (-.22,0,.22):
   hit,p,_,_,o,_=scene.ray_cast(deps,Vector((CENTER[0]+dx,CENTER[1]+dy,z+2)),Vector((0,0,-1)),distance=2.2)
   assert hit and o.name==NAME and p.z>z+.1,(dx,dy,o.name if hit else None,'rock must remain visible')
   visible+=1
 return {'north_rock_mesh':1,'closed_positive_volume_m3':round(v,3),'old_lawn_vertex_probes':len(verts),'footprint_probes':len(zs),'visible_rock_scene_rays':visible,'height_m':round(max(p.z for p in verts)-z,3)}
