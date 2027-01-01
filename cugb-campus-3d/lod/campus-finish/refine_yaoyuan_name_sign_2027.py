"""Blue folded Yaoyuan name marker, two opposite official panorama views."""
import bpy,bmesh,math,hashlib
from pathlib import Path
from mathutils import Vector,Matrix
COL='垚园 · 逸夫楼南西草缘园名牌 2027'
PFX='垚园牌 · '
GRASS='B017 · 树下草地'
ROAD='东门斜路 · 连续车步共享灰面'
APPROACH='footway · w1046074491'
CENTER=Vector((430.8,82.1,0))
N=Vector((-.835,-.55,0)).normalized()
U=Vector((-N.y,N.x,0))
Z=Vector((0,0,1))
WIDTH=1.35
OUTER=((.285,-.012),(.285,.50),(-.29,1.065),(-.36,1.065),(-.36,-.012))
SOURCE='校方024/b(63820743)正面及025/l(63820744)反向背面，2022校园景观命名。真实位置估配。'
def mat(n,rgb,rough):
 m=bpy.data.materials.new(PFX+n);m.diffuse_color=(*rgb,1);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*rgb,1);p.inputs['Roughness'].default_value=rough
 return m
def sig(o):return hashlib.sha256(repr((tuple(tuple(r) for r in o.matrix_world),tuple(tuple(v.co) for v in o.data.vertices),tuple((tuple(p.vertices),p.material_index) for p in o.data.polygons),tuple(m.name for m in o.data.materials),o.hide_render,o.hide_viewport)).encode()).hexdigest()
def xyz(u,d,h):return CENTER+u*U+d*N+h*Z
def qhit(o,p,v,d=2):
 m=o.matrix_world;iv=m.inverted();ok,q,_,_=o.ray_cast(iv@p,iv.to_3x3()@v,distance=d);return m@q if ok else None
def grass(scene,q):
 o=scene.objects[GRASS];h=qhit(o,Vector((q.x,q.y,1)), -Z,1.4);assert h is not None,(q.x,q.y);return h.z
def slab(c,name,verts,faces,m):
 me=bpy.data.meshes.new(PFX+name);me.from_pydata(verts,[],faces);me.update()
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0;bm.to_mesh(me);bm.free();me.update()
 o=bpy.data.objects.new(PFX+name,me);c.objects.link(o);me.materials.append(m);return o
def line_group(c,name,lines,material,depth):
 cu=bpy.data.curves.new(PFX+name,'CURVE');cu.dimensions='3D';cu.bevel_depth=depth;cu.bevel_resolution=1
 for line in lines:
  s=cu.splines.new('POLY');s.points.add(len(line)-1)
  for a,p in zip(s.points,line):a.co=(*p,1)
 ob=bpy.data.objects.new(cu.name,cu);c.objects.link(ob);cu.materials.append(material);return ob
def apply_yaoyuan_name_sign_2027(scene):
 assert bpy.data.collections.get(COL) is None
 for name in (GRASS,ROAD,APPROACH):assert scene.objects.get(name)
 for u in (-.62,0,.62):
  for d in (-.31,0,.25):
   q=xyz(u,d,.0);z=grass(scene,q);ok,p,_,_,o,_=scene.ray_cast(scene.view_layers[0].depsgraph,q+Z*1.3,-Z,distance=1.6)
   assert ok and o.name==GRASS and abs(p.z-z)<.001,(u,d,o.name if o else None,p.z)
 c=bpy.data.collections.new(COL);scene.collection.children.link(c);c['资料']=SOURCE;c['限制']='只建证据有序的垚园蓝牌。晶园牌所在草岸原模型缺位，未推断或制造其基底。未复制校徽及照片、未添小字。'
 for n in (GRASS,ROAD,APPROACH):c['旧签名·'+n]=sig(scene.objects[n])
 z=grass(scene,CENTER);blue=mat('景观蓝',(.015,.155,.36),.61);pale=mat('暖白面',(.76,.78,.75),.73);ink=mat('青灰山纹',(.095,.14,.17),.82);white=mat('浅白字和边线',(.9,.92,.90),.61)
 verts=[xyz(u,d,z+h) for u in (-WIDTH/2,WIDTH/2) for d,h in OUTER];faces=[(0,1,2,3,4),(9,8,7,6,5)]+[(i,(i+1)%5,(i+1)%5+5,i+5) for i in range(5)]
 body=slab(c,'完整折角蓝色箱体',verts,faces,blue)
 bev=body.modifiers.new('薄边过渡','BEVEL');bev.width=.009;bev.segments=2
 panel=[xyz(u,d,z+h) for d in (.287,.297) for u,h in ((-.585,.028),(.625,.028),(.625,.484),(-.585,.484))]
 slab(c,'下部浅白薄面板',panel,[(0,3,2,1),(4,5,6,7),*((i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4))],pale)
 # The actually visible pattern is three nested peaks over several parallel strokes.
 lines=[]
 for cx,h,w in ((-.32,.314,.24),(.0,.388,.34),(.34,.318,.23)):
  for k in range(5):
   ww=w-k*.029;hh=h-k*.037
   lines.append([xyz(cx-ww,.302,z+.118),xyz(cx,.302,z+hh),xyz(cx+ww,.302,z+.118)])
 for k in range(4):
  y=.092-k*.020;lines.append([xyz(-.515+k*.09,.302,z+y),xyz(.57-k*.09,.302,z+y+.006)])
 line_group(c,'下板三峰与水平线纹',lines,ink,.0038)
 rise=(Z*.565-N*.575).normalized();normal=U.cross(rise).normalized();assert normal.dot(N)>.5
 base=xyz(0,.285,z+.50)
 def top(u,v):return base+U*u+rise*v+normal*.004
 border=[]
 for vv in (.105,.67):
  border.append([top(-.58,vv),top(.59,vv)])
  for s in (-1,1):
   a=s*.58;border.append([top(a,vv+.022),top(a-s*.045,vv+.022),top(a-s*.045,vv+.04),top(a,vv+.04),top(a,vv+.022)])
 line_group(c,'上斜面细线装饰',border,white,.002)
 font=bpy.data.fonts.load(str(Path(__file__).with_name('YaoyuanSignSans.otf')),check_existing=True)
 if not font.packed_file:font.pack()
 def label(n,body,u,v,size):
  cu=bpy.data.curves.new(PFX+n,'FONT');cu.font=font;cu.body=body;cu.size=size;cu.align_x='CENTER';cu.align_y='CENTER';cu.resolution_u=10;cu.extrude=.0006
  ob=bpy.data.objects.new(cu.name,cu);c.objects.link(ob);cu.materials.append(white);m=Matrix((U,rise,normal)).transposed().to_4x4();m.translation=top(u,v)+normal*.003;ob.matrix_world=m
 label('可编辑园名','垚 园',.035,.388,.318)
 label('可编辑学校字样','中国地质大学',-.30,.738,.058)
 scene.view_layers[0].update();return check_yaoyuan_name_sign_2027(scene)
def check_yaoyuan_name_sign_2027(scene):
 c=bpy.data.collections[COL];assert len(c.objects)==6
 body=c.objects[PFX+'完整折角蓝色箱体'];panel=c.objects[PFX+'下部浅白薄面板']
 volume=0
 for o in (body,panel):
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges);v=bm.calc_volume(signed=True);bm.free();assert v>0;volume+=v
 for n in (GRASS,ROAD,APPROACH):assert sig(scene.objects[n])==c['旧签名·'+n]
 contacts=0
 for u in (-.60,0,.60):
  for d in (-.30,0,.25):
   q=xyz(u,d,0);z=grass(scene,q);p=qhit(body,q+Z*1.3,-Z,1.5);assert p is not None and p.z>z
   bottom=qhit(body,Vector((q.x,q.y,z-.04)),Z,.10);assert bottom is not None and abs(bottom.z-z)<.025;contacts+=1
 labels=[o for o in c.objects if o.type=='FONT'];assert sorted(o.data.body for o in labels)==sorted(('垚 园','中国地质大学')) and all(o.data.font.packed_file for o in labels)
 textchecks=0
 for o in labels:
  normal=o.matrix_world.to_3x3()@Z
  for u in (-.12,0,.12):
   p=o.matrix_world@Vector((u,0,0));hit=qhit(body,p+normal*.10,-normal,.15);assert hit is not None and .001<(p-hit).dot(normal)<.02,(p,hit);textchecks+=1
 # The new body and all panels must remain entirely on the documented B017 grass.
 vertices=[body.matrix_world@v.co for v in body.data.vertices]
 for p in vertices:grass(scene,p)
 roadcheck=0
 for u in (-.55,0,.55):
  for d in (.35,.65,1.0):
   p=xyz(u,d,1);assert qhit(scene.objects[ROAD],p,-Z,2) is None,(u,d)
   roadcheck+=1
 return {'editable_objects':6,'closed_meshes':2,'positive_volume_m3':round(volume,3),'actual_grass_contacts':contacts,'text_backing_checks':textchecks,'road_clearance_probes':roadcheck,'old_grass_road_approach_preserved':True,'position_visual_estimate_m':[round(CENTER.x,2),round(CENTER.y,2)]}
