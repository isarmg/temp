"""Four photographed static stone display groups near B033 west entrance; visually estimated not surveyed."""
import bpy,bmesh,math,random,hashlib
from mathutils import Vector
from build_east_gate import noise_mat
COL='B033 · 教10西门 · 道侧岩石陈列 2027'
PREFIX='教10西门道侧 · '
GROUND='OSM 校园地表'
ROAD='residential · w437731458'
APRON='教10西门 · 门前至道路浅灰砖铺通道'
SOURCE='校方全景035 / 63820754 l 与036 / 63820755 r，反向可辨同一组块石，照片年代与尺寸非实测。'
# Approximate centre, extents and vertical height of each photographed visible body.
# X east of mapped road, Y south of new coherent B033 approach; no extension to unobserved garden.
BLOCKS=(
('北组赭石承台','ochre',429.52,-76.80,.96,.78,.48,0.,11),
('北组孔纹灰石','gray',429.52,-76.80,.98,.80,.54,.46,12),
('中组厚灰底石','dark',430.88,-78.03,1.49,.98,.49,0.,21),
('中组方赭石','ochre',430.75,-78.00,1.13,.82,.49,.47,22),
('内侧低底块','dark',431.42,-79.45,.98,.68,.34,0.,31),
('内侧暖棕石块','brown',431.43,-79.45,.94,.63,.49,.32,32),
('南组矮赭石承台','brown',428.44,-80.60,.78,.68,.39,0.,41),
('南组竖立灰纹石','gray',428.44,-80.60,.77,.56,.90,.37,42),
)
def signature(o):
 return hashlib.sha256(repr((tuple(tuple(r) for r in o.matrix_world),tuple(tuple(v.co) for v in o.data.vertices),tuple((tuple(p.vertices),p.material_index) for p in o.data.polygons),tuple(m.name for m in o.data.materials),o.hide_render,o.hide_viewport)).encode()).hexdigest()

def ground(scene,x,y):
 o=scene.objects[GROUND];m=o.matrix_world;iv=m.inverted();hit,p,_,_=o.ray_cast(iv@Vector((x,y,2)),iv.to_3x3()@Vector((0,0,-1)),distance=4)
 assert hit,(x,y);return (m@p).z

def closed(o):
 bm=bmesh.new();bm.from_mesh(o.data);n=len(bm.verts);assert all(e.is_manifold for e in bm.edges),(o.name,'nonmanifold');v=bm.calc_volume(signed=True);bm.free();assert v>0,(o.name,v);return n,v

def points(x,y,w,d):
 for i in (-.46,0,.46):
  for j in (-.46,0,.46):yield x+i*w,y+j*d
def scenehit(scene,dg,x,y,h=1.65):
 ok,p,_,_,ob,_=scene.ray_cast(dg,Vector((x,y,h)),Vector((0,0,-1)),distance=3)
 return ob if ok else None,p.z if ok else None
def stone_mesh(c,name,mat,x,y,w,d,h,z,seed):
 # Bevel-like corner chamfers, irregular layer width and rough top, entirely modeled geometry.
 rng=random.Random(seed)
 rings=((-1,-.72),(-.74,-1),(.72,-1),(1,-.70),(1,.72),(.74,1),(-.72,1),(-1,.74))
 verts=[];faces=[]
 for level,s in ((0,.88),(.14,1),(.81,.97),(1,.80)):
  for i,(u,v) in enumerate(rings):
   jitter=1+rng.uniform(-.045,.045);zz=z+h*level+(rng.uniform(-.035,.035)*h if level else 0)
   # Keep the north face of the perforated block unwarped across the central face.
   if seed==12 and i in (5,6):jitter=1
   verts.append((x+u*w*.5*s*jitter,y+v*d*.5*s*jitter,zz))
 faces.append(tuple(reversed(range(8))))
 for j in range(3):
  for i in range(8):k=(i+1)%8;faces.append((j*8+i,j*8+k,(j+1)*8+k,(j+1)*8+i))
 # top centre permits mildly irregular acute rock surface without nonplanar ngon.
 t=len(verts);verts.append((x+.05*w,y-.03*d,z+h*1.015))
 for i in range(8):faces.append((24+i,24+(i+1)%8,t))
 me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update()
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3]);bm.to_mesh(me);bm.free();me.update()
 o=bpy.data.objects.new(name,me);c.objects.link(o);me.materials.append(mat);return o

def apply_teach10_west_rock_display_2027(scene):
 assert not bpy.data.collections.get(COL)
 for n in (GROUND,ROAD,APRON):assert scene.objects.get(n),n
 dg=bpy.context.evaluated_depsgraph_get();pre=0
 for _,_,x,y,w,d,h,z,seed in BLOCKS:
  if z:continue
  for a,b in points(x,y,w,d):
   ob,zz=scenehit(scene,dg,a,b);assert ob and ob.name==GROUND and abs(zz-ground(scene,a,b))<.001,(a,b,ob.name if ob else None);pre+=1
 c=bpy.data.collections.new(COL);scene.collection.children.link(c);c['来源']=SOURCE;c['限制']='仅新增两照片相互核对的四组近道石块；非测绘；没有推定材质矿种、牌文、原功能、围栏或红顶小屋。';c['旧地表']=signature(scene.objects[GROUND]);c['旧道路']=signature(scene.objects[ROAD]);c['旧门前铺面']=signature(scene.objects[APRON]);c['施工前地面探测']=pre
 mats={k:noise_mat(PREFIX+k,a,b,.88,5.7,85,.012) for k,a,b in [('gray','75756c','ada89b'),('ochre','8a6038','b58d58'),('dark','50534d','797c72'),('brown','825f47','ac8b70')]}
 for name,k,x,y,w,d,h,z,seed in BLOCKS:
  o=stone_mesh(c,PREFIX+name,mats[k],x,y,w,d,h,ground(scene,x,y)+z-.021,seed)
  if seed==12:
   # Visible circular shallow recesses facing the northern approach; no invented through bores.
   cutters=[]
   for row,n in enumerate((3,5,5,6,5)):
    for j in range(n):
     u=(j-(n-1)/2)*.104+(.021 if row%2 else -.014)
     zz=ground(scene,x,y)+z-.021+.105+row*.078
     bpy.ops.mesh.primitive_cylinder_add(vertices=16,radius=.029,depth=.24,location=(x+u,y+d*.5-.068,zz),rotation=(math.pi/2,0,0))
     cutter=bpy.context.object;cutters.append(cutter)
   bpy.ops.object.select_all(action='DESELECT')
   for a in cutters:a.select_set(True)
   bpy.context.view_layer.objects.active=cutters[0];bpy.ops.object.join();cut=cutters[0];cut.select_set(False);o.select_set(True);bpy.context.view_layer.objects.active=o
   mod=o.modifiers.new('实见浅圆凹口','BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=cut;bpy.ops.object.modifier_apply(modifier=mod.name);bpy.data.objects.remove(cut,do_unlink=True)
   # Recalculate normals after boolean.
   bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free()
   o['孔纹']='实景可辨交错圆凹口；近似24个可编辑凹槽，非深度测量。'
  closed(o)
 bpy.context.view_layer.update();return check_teach10_west_rock_display_2027(scene)

def check_teach10_west_rock_display_2027(scene):
 c=bpy.data.collections[COL];assert len(c.objects)==8
 for n,key in ((GROUND,'旧地表'),(ROAD,'旧道路'),(APRON,'旧门前铺面')):assert signature(scene.objects[n])==c[key],n
 dg=bpy.context.evaluated_depsgraph_get();visible=0;vsum=0;nverts=0
 for name,k,x,y,w,d,h,z,seed in BLOCKS:
  o=c.objects[PREFIX+name];n,v=closed(o);vsum+=v;nverts+=n
  if z:
   for a,b in points(x,y,w*.65,d*.65):
    ob,zz=scenehit(scene,dg,a,b);assert ob==o and zz>ground(scene,a,b)+z+.16,(name,a,b,ob.name if ob else None,zz);visible+=1
 controls=0
 for x,y in ((427,-77),(426,-78),(426,-79),(427,-80),(430,-74),(431,-74),(432,-74),(432,-75),(433,-77),(433,-80),(429,-82),(428,-83)):
  ob,zz=scenehit(scene,dg,x,y);assert ob and not ob.name.startswith(PREFIX),(x,y,ob.name if ob else None);controls+=1
 p=c.objects[PREFIX+'北组孔纹灰石'];assert len(p.data.vertices)>100 and len(p.data.polygons)>100
 # Probe the actual perforated north face with paired nearby non-penetrating rays.
 holes=0
 x,y,w,d,h,z=429.52,-76.80,.98,.80,.54,.46
 zz=ground(scene,x,y)+z-.021
 iv=p.matrix_world.inverted();m=p.matrix_world
 for row,n in enumerate((3,5,5,6,5)):
  for j in range(n):
   u=(j-(n-1)/2)*.104+(.021 if row%2 else -.014)
   def facehit(xx):
    ok,q,_,_=p.ray_cast(iv@Vector((xx,y+.8,zz+.105+row*.078)),iv.to_3x3()@Vector((0,-1,0)),distance=1.5)
    assert ok;return (m@q).y
   cavity=facehit(x+u);surface=facehit(x+u+.044)
   if surface-cavity>.025:holes+=1
 assert holes>=20,holes
 return {'closed_meshes':8,'visible_upper_probes':visible,'outside_controls':controls,'verified_shallow_cavities':holes,'old_ground_probes':c['施工前地面探测'],'old_ground_road_apron_preserved':True,'mesh_vertices':nverts,'volume_m3':round(vsum,3)}
