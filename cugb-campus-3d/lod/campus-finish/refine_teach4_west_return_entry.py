"""B029 south front of recessed west wing: visible elevated side entrance."""
import bpy,bmesh,math,json,hashlib
from mathutils import Vector
COL='B029 · 教4楼 | 西翼南侧实景抬高门阶'
P='教4西退翼高门 · '
A=Vector((302.428,145.884,0))
U=(Vector((314.622,146.139,0))-A).normalized()
N=Vector((U.y,-U.x,0))
A0=8.02;P0=10.0;P1=11.98;T0=.225;T1=1.51
RISE=.86;BOT=-.035;STEPS=6
def p(a,d,z):return A+a*U+d*N+Vector((0,0,z))
def sig(o):
 h=hashlib.sha256();h.update(str(tuple(tuple(r)for r in o.matrix_world)).encode())
 for v in o.data.vertices:h.update(str(tuple(v.co)).encode())
 h.update(str((len(o.data.polygons),o.hide_render,o.hide_viewport)).encode());return h.hexdigest()
def protect(s):
 c={}
 for o in s.objects:
  if o.type!='MESH' or o.name.startswith(P):continue
  if o.name.startswith(('教4','B029')) or o.name in ('OSM 校园地表','自然分枝树干','分段绿篱（非逐株定位）'):c[o.name]=sig(o);continue
  q=[o.matrix_world@Vector(v) for v in o.bound_box];a=[(v-A).dot(U)for v in q];b=[(v-A).dot(N)for v in q]
  if min(a)<P1+1 and max(a)>A0-1 and min(b)<T1+1 and max(b)>T0-.4:c[o.name]=sig(o)
 return c
def mat(n,c,r=.6):
 m=bpy.data.materials.new(P+n);m.diffuse_color=(*c,1);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;return m
def solid(c,n,vs,fs,m):
 me=bpy.data.meshes.new(P+n);me.from_pydata(vs,[],fs);me.update();bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free()
 o=bpy.data.objects.new(P+n,me);c.objects.link(o);me.materials.append(m);return o
def box(c,n,a,b,d,e,z,r,m):
 vs=[p(x,y,h)for h in(z,r)for x,y in((a,d),(b,d),(b,e),(a,e))]
 return solid(c,n,vs,((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)),m)
def pipe(c,n,a,b,r,m):
 q=p(*a);w=p(*b);t=(w-q).normalized();u=t.orthogonal().normalized();v=t.cross(u).normalized();k=12
 vs=[h+r*(u*math.cos(i*math.tau/k)+v*math.sin(i*math.tau/k))for h in(q,w)for i in range(k)]
 fs=[tuple(reversed(range(k))),tuple(range(k,2*k))]+[(i,(i+1)%k,k+(i+1)%k,k+i)for i in range(k)]
 return solid(c,n,vs,fs,m)
def curve_plate(c,a,i,m):
 # 2026 view shows broad steel plate with rounded leading edge and open circular holes.
 # Constant thickness, tapered contour follows the old photograph rather than fine hardware detail.
 pts=[(.22,3.395),(.22,3.23),(1.42,3.192)]
 for j in range(1,13):
  th=-math.pi/2+j*math.pi/12;pts.append((1.42+.057*math.cos(th),3.249+.057*math.sin(th)))
 pts.extend([(1.42,3.306),(.23,3.395)]);pts=pts[:-1]
 # Remove exact duplicate endpoints, keep manifold extrusion.
 clean=[]
 for q in pts:
  if not clean or (abs(q[0]-clean[-1][0])+abs(q[1]-clean[-1][1]))>1e-6:clean.append(q)
 k=len(clean)
 vs=[p(a+da,d,z)for da in(-.035,.035)for d,z in clean]
 fs=[tuple(reversed(range(k))),tuple(range(k,2*k))]+[(j,(j+1)%k,k+(j+1)%k,k+j)for j in range(k)]
 o=solid(c,f'穿孔承托 {i}',vs,fs,m)
 for j,d in enumerate((.72,1.25)):
  z=3.275-(d-.72)*.025;rad=.038
  vs=[p(a+da,d+rad*math.cos(jj*math.tau/32),z+rad*math.sin(jj*math.tau/32))for da in(-.12,.12)for jj in range(32)]
  fs=[tuple(reversed(range(32))),tuple(range(32,64))]+[(k,(k+1)%32,32+(k+1)%32,32+k)for k in range(32)]
  cut=solid(c,'临时孔刀',vs,fs,m);mod=o.modifiers.new('实心通孔','BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=cut
  bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.modifier_apply(modifier=mod.name);o.select_set(False);bpy.data.objects.remove(cut,do_unlink=True)
 return o
def ray(s,a,t,z,vec,dist):return s.ray_cast(bpy.context.view_layer.depsgraph,p(a,t,z),vec,distance=dist)
def nm(h):return h[4].name if h[0]else None
def ground_samples():
 for i in range(27):
  for j in range(7):
   yield A0+.035+(P1-A0-.07)*i/26,.30+(T1-.30-.035)*j/6
def apply(scene=None):
 s=scene or bpy.context.scene;assert not bpy.data.collections.get(COL);old=protect(s);assert len(old)>70
 n=0
 for a,t in ground_samples():
  h=ray(s,a,t,1.2,Vector((0,0,-1)),1.4)
  assert nm(h)=='OSM 校园地表' and abs(h[1].z+.02)<.006,(a,t,tuple(p(a,t,0)),nm(h));n+=1
  if t>=.5:
   h=ray(s,a,t,3.6,Vector((0,0,-1)),3.8);assert nm(h)=='OSM 校园地表',(a,t,'head clearance',nm(h));n+=1
 # Confirm no existing alternate real step/door; all old side faces were the earlier schematic.
 for a in (10.25,10.65,11.05,11.45,11.75):
  for z in (.95,1.5,2.1,2.8,3.2):
   h=ray(s,a,1.7,z,-N,1.8);assert (nm(h)or'').startswith('教4临路西端 · '),(a,z,nm(h));n+=1
 c=bpy.data.collections.new(COL);s.collection.children.link(c);c['旧签名']=json.dumps(old,sort_keys=True,ensure_ascii=False);c['旧支持']=n;c['依据']='2022-12修缮照214816、校方全景009/l与2026-08经管校友活动312870；可见外部平台、栏杆、深色门面和穿孔罩，不推断内部。'
 stairs=mat('浅灰石',(.49,.50,.48),.8);base=mat('深石基',(.075,.092,.10),.78);steel=mat('浅银栏',(.59,.63,.63),.32);dark=mat('深蓝灰棚梁',(.05,.09,.12),.4);glass=mat('玻璃棚',(.24,.38,.42),.23);door=mat('浅门暗面',(.05,.075,.085),.29)
 # The stair rises eastward along existing wall to an exterior landing. The low side is not a ramp.
 pch=(P0-A0)/STEPS
 for i in range(STEPS):
  a=A0+i*pch;b=a+pch;h=(i+1)*RISE/STEPS
  box(c,f'石阶 {i+1}',a,b,T0,T1,BOT,h,stairs)
 box(c,'门前高平台',P0,P1,T0,T1,BOT,RISE,base)
 box(c,'平台浅石铺面',P0,P1,T0,T1,RISE-.045,RISE+.005,stairs)
 # Visible closed shallow external dark door face. No incision into existing structure or new usable interior.
 box(c,'深色高门面',10.18,11.78,.245,.445,RISE+.01,3.08,door)
 for a in (10.18,10.98,11.78):box(c,'门边框 '+str(a),a-.032,a+.032,.44,.48,RISE+.01,3.095,dark)
 for z in (RISE+.032,2.61,3.075):box(c,'门横框 '+str(z),10.15,11.81,.44,.48,z-.025,z+.025,dark)
 # Slanted handrail and straight landing rail; photo profile and thin vertical infill.
 for j in range(STEPS+1):
  a=A0+j*pch;z=min(RISE,(j+1)*RISE/STEPS)
  pipe(c,'斜段栏柱 '+str(j),(a,T1-.065,z),(a,T1-.065,z+.83),.022,steel)
 for i in range(1,7):
  a=P0+i*(P1-P0)/6;pipe(c,'水平栏柱 '+str(i),(a,T1-.065,RISE),(a,T1-.065,RISE+.83),.022,steel)
 pipe(c,'斜扶手',(A0,T1-.065,RISE/STEPS+.83),(P0,T1-.065,RISE+.83),.037,steel)
 pipe(c,'平台扶手',(P0,T1-.065,RISE+.83),(P1,T1-.065,RISE+.83),.037,steel)
 # Three visible broad brackets with genuine holes, under uninterrupted glass sheet.
 for i,a in enumerate((9.86,10.79,11.72),1):curve_plate(c,a,i,dark)
 z0,z1=3.397,3.303
 v=[p(a,d,z+dz)for dz in(-.008,.008)for a,d,z in((9.65,.20,z0),(11.98,.20,z0),(11.98,1.52,z1),(9.65,1.52,z1))]
 solid(c,'薄玻璃棚',v,((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)),glass)
 bpy.context.view_layer.update();return check(s)
def check(scene=None):
 s=scene or bpy.context.scene;c=bpy.data.collections[COL]
 assert protect(s)==json.loads(c['旧签名'])
 for o in c.objects:
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges),(o.name,'not closed');bm.free()
 n=0
 # Read the full clear tread width between the exterior door projection and rail.
 # Prior supports sampled the entire footprint, including rail/door attachment strip.
 for i in range(28):
  a=A0+.035+(P1-A0-.07)*i/27
  for j in range(7):
   t=.51+(1.36-.51)*j/6
   hgt=RISE+.005 if a>=P0 else (math.floor((a-A0)/((P0-A0)/STEPS))+1)*RISE/STEPS
   label='平台浅石铺面' if a>=P0 else '石阶 '+str(math.floor((a-A0)/((P0-A0)/STEPS))+1)
   h=ray(s,a,t,1.18,Vector((0,0,-1)),1.4)
   assert nm(h)==P+label and abs(h[1].z-hgt)<.01,(a,t,nm(h),h[1].z,hgt);n+=1
 # Both lips of every step seam have the expected separate tread and height.
 for k in range(1,STEPS+1):
  x=A0+k*(P0-A0)/STEPS
  for sign in (-1,1):
   cell=k+(sign>0);label='平台浅石铺面' if cell>STEPS else '石阶 '+str(cell)
   z=RISE+.005 if cell>STEPS else cell*RISE/STEPS
   h=ray(s,x+sign*.015,.93,1.18,Vector((0,0,-1)),1.4)
   assert nm(h)==P+label and abs(h[1].z-z)<.01,(k,sign,nm(h));n+=1
 # Door's measured outer contact lies just above landing, not at an arbitrary levitating height.
 door=s.objects[P+'深色高门面'];assert abs(min(v.co.z for v in door.data.vertices)-(RISE+.01))<1e-5
 for i,a in enumerate((9.86,10.79,11.72),1):
  for d in (.72,1.25):
   z=3.275-(d-.72)*.025
   h=ray(s,a-.18,d,z,U,.36);assert nm(h)!=P+f'穿孔承托 {i}',(i,d,'hole blocked');n+=1
   h=ray(s,a-.18,d,z+.049,U,.36);assert nm(h)==P+f'穿孔承托 {i}',(i,d,'plate missing',nm(h));n+=1
 for a in (10.38,10.80,11.18,11.62):
  for z in (1.02,1.30,1.51,1.88,2.12,2.86):
   h=ray(s,a,1.25,z,-N,1.25);assert nm(h)==P+'深色高门面',(a,z,nm(h));n+=1
 for a in (8.14,8.72,9.31,9.88,10.30,10.87,11.54):
  # Check actual rail from outside at its expected continuous slope/landing height.
  z=(RISE/STEPS+.83+(RISE-RISE/STEPS)*(a-A0)/(P0-A0)) if a<P0 else RISE+.83
  h=ray(s,a,T1+.2,z,-N,.6);assert nm(h) and nm(h).startswith(P) and '扶手' in nm(h),(a,z,nm(h));n+=1
 for a in (9.80,10.6,11.55):
  h=ray(s,a,1.42,3.63,Vector((0,0,-1)),.5);assert nm(h)==P+'薄玻璃棚',(a,nm(h));n+=1
 print('B029 recessed west wing raised entrance:',len(c.objects),'meshes;',c['旧支持'],'original support/wall probes;',n,'tread, facade, canopy and through-hole checks;',len(protect(s)),'protected old meshes');return n
