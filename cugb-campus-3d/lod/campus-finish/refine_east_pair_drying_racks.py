"""September 2026 photo-observed green courtyard drying poles and only clear cord spans."""
import math,bpy,bmesh
from mathutils import Vector
from east_pair_side_courts import A,U,N,NORTH,SOUTH,TOP
COL='东1东2楼2026侧院 · 实见绿杆晾晒设施'
SOURCE='校方2026-09后勤原图314475，按两楼足迹转角与轴线消失点回投足点；仅16可辨固定绿柱、12可见方向绳段，遮挡处不猜；尺寸视觉估配。'
# row: side (north -), nominal height above hard paving, individually resolved feet from pinhole fit.
ROWS=(('北外',-1,2.08,((25.2,-8.42),(27.3,-8.42),(29.8,-8.42),(32.1,-8.42),(34.5,-8.42),(37.5,-8.42))),
      ('北内',-1,2.08,((24.65,-5.25),(27.,-5.25),(29.25,-5.25),(31.6,-5.25),(34.3,-5.25))),
      ('南外',1,2.20,((23.2,12.65),(25.9,12.65),(28.45,12.65))),
      ('南内',1,2.08,((23.35,6.8),(31.,7.0))))
# Intervening southern inner row is obscured by trees; no fabricated connecting cord or hidden posts.
EDGES=tuple((r,i,r,i+1) for r in (0,1,2) for i in range(len(ROWS[r][3])-1))+((0,0,1,0),)
R=.046

def pt(u,v,z):return A+U*u+N*v+Vector((0,0,z))
def pole_name(r,i):return '晾晒绿杆 · '+ROWS[r][0]+f'{i+1:02d}'
def cord_name(e):r,i,s,j=e;return '晾晒绳 · '+ROWS[r][0]+f'{i+1:02d}—'+ROWS[s][0]+f'{j+1:02d}'
def base(r,i):u,v=ROWS[r][3][i];return pt(u,v,TOP)
def top(r,i):return base(r,i)+Vector((0,0,ROWS[r][2]-.045))

def material(name,color):
 m=bpy.data.materials.get(name)
 if m:return m
 m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*color,1);p.inputs['Metallic'].default_value=.25 if '柱' in name else 0;p.inputs['Roughness'].default_value=.53;return m

def mesh(col,name,v,f,mat):
 me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);me.update()
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
 ob=bpy.data.objects.new(name,me);col.objects.link(ob);me.materials.append(mat);ob['照片依据']=SOURCE
 for p in me.polygons:p.use_smooth=len(p.vertices)==4
 return ob

def tube(col,name,points,r,mat,n=16):
 v=[];f=[]
 for j,p in enumerate(points):
  d=(points[min(j+1,len(points)-1)]-points[max(j-1,0)]).normalized();ref=Vector((0,0,1)) if abs(d.z)<.9 else Vector((1,0,0));a=d.cross(ref).normalized();b=d.cross(a).normalized()
  for i in range(n):
   ang=math.tau*i/n;v.append(tuple(p+r*(a*math.cos(ang)+b*math.sin(ang))))
 f.append(tuple(reversed(range(n))))
 for j in range(len(points)-1):
  for i in range(n):k=(i+1)%n;f.append((j*n+i,j*n+k,(j+1)*n+k,(j+1)*n+i))
 f.append(tuple((len(points)-1)*n+i for i in range(n)))
 return mesh(col,name,v,f,mat)

def precheck(scene):
 deps=bpy.context.evaluated_depsgraph_get();count=0;cords=0
 for r,(_,side,h,feet) in enumerate(ROWS):
  for i,_ in enumerate(feet):
   b=base(r,i)
   for dx,dy in ((0,0),(.10,0),(-.10,0),(0,.10),(0,-.10)):
    p=b+Vector((dx,dy,.67));hit,z,_,_,o,_=scene.ray_cast(deps,p,Vector((0,0,-1)),distance=.9)
    assert hit and o.name==(NORTH if side<0 else SOUTH) and abs(z.z-TOP)<.004,(r,i,p,o.name if hit else None,'actual old court required')
    count+=1
 for r,i,s,j in EDGES:
  a,b=top(r,i),top(s,j);v=b-a
  hit,z,_,_,o,_=scene.ray_cast(deps,a,v.normalized(),distance=v.length)
  assert not hit,(r,i,s,j,o.name if hit else None,'old geometry crossing cord')
  cords+=1
 return count,cords

def apply_east_pair_drying_racks(scene,parent):
 if bpy.data.collections.get(COL):return check_east_pair_drying_racks(scene)
 pre=precheck(scene)
 c=bpy.data.collections.new(COL);parent.children.link(c);c['实景依据']=SOURCE
 pm=material('晾晒固定绿柱 · 低光泽深绿漆',(.035,.31,.095));cm=material('晾晒细绳 · 淡绿',(.13,.53,.25))
 for r,(_,side,h,feet) in enumerate(ROWS):
  for i,_ in enumerate(feet):
   b=base(r,i);tube(c,pole_name(r,i),[b-Vector((0,0,.018)),b+Vector((0,0,h))],R,pm)
 for e in EDGES:
  r,i,s,j=e;a,b=top(r,i),top(s,j);v=b-a;P=[]
  for k in range(13):
   t=k/12;P.append(a+t*v-Vector((0,0,.035*4*t*(1-t))))
  tube(c,cord_name(e),P,.009,cm,10)
 bpy.context.view_layer.update();result=check_east_pair_drying_racks(scene);result['original_court_visibility_rays_before']=pre[0];result['old_clear_cord_paths_before']=pre[1];return result

def check_east_pair_drying_racks(scene):
 c=bpy.data.collections[COL];poles=sum(len(x[3]) for x in ROWS);assert poles==16 and len(EDGES)==12 and len(c.objects)==poles+len(EDGES)
 names={pole_name(r,i) for r,row in enumerate(ROWS) for i in range(len(row[3]))}|{cord_name(e) for e in EDGES};assert {o.name for o in c.objects}==names
 for o in c.objects:
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0,o.name;bm.free()
 deps=bpy.context.evaluated_depsgraph_get();support=hits=0
 for r,(_,side,h,feet) in enumerate(ROWS):
  floor=scene.objects[NORTH if side<0 else SOUTH];iv=floor.matrix_world.inverted()
  for i,_ in enumerate(feet):
   b=base(r,i)
   hit,p,_,_=floor.ray_cast(iv@(b+Vector((0,0,.35))),iv.to_3x3()@Vector((0,0,-1)),distance=.65)
   assert hit and abs((floor.matrix_world@p).z-TOP)<.004;support+=1
   ht,p,_,_,o,_=scene.ray_cast(deps,b+Vector((0,0,h+.12)),Vector((0,0,-1)),distance=.25)
   assert ht and o.name==pole_name(r,i) and abs(p.z-b.z-h)<.01,(r,i,o.name if ht else None);hits+=1
 cords=0
 for e in EDGES:
  r,i,s,j=e;a,b=top(r,i),top(s,j);o=scene.objects[cord_name(e)];iv=o.matrix_world.inverted()
  for t in (.25,.5,.75):
   p=a.lerp(b,t)-Vector((0,0,.035*4*t*(1-t)))
   h,z,_,_=o.ray_cast(iv@(p+Vector((0,0,.08))),iv.to_3x3()@Vector((0,0,-1)),distance=.16)
   assert h and abs((o.matrix_world@z).z-p.z)<.014,(e,t);cords+=1
 # Entire native geometry stays beyond existing 4m center walkway and well outside the north-agent east-side zone.
 for o in c.objects:
  for v in o.data.vertices:
   p=o.matrix_world@v.co;q=p-A;assert abs(q.dot(N))>5.0 and p.x<100 and p.y>218,(o.name,p)
 return {'visible_green_poles':poles,'visible_cord_spans':len(EDGES),'closed_editable_meshes':len(c.objects),'native_ground_support_rays':support,'native_pole_top_scene_hits':hits,'native_cord_probes':cords,'central_walkway_unchanged':True,'no_hidden_south_spans':True}
