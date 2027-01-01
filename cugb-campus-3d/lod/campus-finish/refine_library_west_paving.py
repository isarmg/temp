"""B016 western access: only clearly evidenced continuous stone paving; no inferred lawn/parking slots."""
import bpy,bmesh,math,hashlib,json
from mathutils import Vector
COL='B016 · 图书馆 | 西侧连续石板通行及停车带'
NAME='B016西铺面 · 西侧连续石板'
ROAD='residential · w437731463'; TERRAIN='OSM 校园地表'; TREE='自然分枝树干'; HEDGE='分段绿篱（非逐株定位）'
YMIN,YMAX=197.25,214.; XMAX=218.25; BOT=-.033;FLAT=-.005

def ray(s,x,y,z=1.25):return s.ray_cast(bpy.context.view_layer.depsgraph,Vector((x,y,z)),Vector((0,0,-1)),distance=2.0)
def objname(h):return h[4].name if h[0] else None
def sig(o):
 h=hashlib.sha256();h.update(str(tuple(tuple(r) for r in o.matrix_world)).encode());h.update(str((len(o.data.vertices),len(o.data.polygons))).encode())
 for v in o.data.vertices:h.update(str(tuple(v.co)).encode())
 return h.hexdigest()
def protected(s):return {o.name:sig(o) for o in s.objects if o.type=='MESH' and (o.name.startswith(('B016西 · ','B016肋 · ','政楼 · 东 · ')) or o.name in (ROAD,TERRAIN,TREE,HEDGE))}
def edge(s,y):
 lo,hi=208.,211.5
 assert objname(ray(s,lo,y))==ROAD and objname(ray(s,hi,y))==TERRAIN,(y,objname(ray(s,lo,y)),objname(ray(s,hi,y)))
 for _ in range(14):
  x=(lo+hi)/2;n=objname(ray(s,x,y))
  if n==ROAD:lo=x
  elif n==TERRAIN:hi=x
  else:raise AssertionError((x,y,n))
 z=ray(s,lo-.01,y)[1].z
 return hi+.015,z

def material():
 m=bpy.data.materials.new(NAME);m.diffuse_color=(.47,.46,.43,1);m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;bs=N.get('Principled BSDF');bs.inputs['Roughness'].default_value=.86
 uv=N.new('ShaderNodeTexCoord');br=N.new('ShaderNodeTexBrick');br.offset=0.5;br.squash=1;br.inputs['Scale'].default_value=1;br.inputs['Brick Width'].default_value=.68;br.inputs['Row Height'].default_value=.48;br.inputs['Mortar Size'].default_value=.0035;br.inputs['Mortar Smooth'].default_value=.0006;br.inputs['Color1'].default_value=(.39,.38,.35,1);br.inputs['Color2'].default_value=(.54,.52,.49,1);br.inputs['Mortar'].default_value=(.255,.245,.225,1)
 L.new(uv.outputs['UV'],br.inputs['Vector']);L.new(br.outputs['Color'],bs.inputs['Base Color']);b=N.new('ShaderNodeBump');b.inputs['Strength'].default_value=.16;b.inputs['Distance'].default_value=.007;b.invert=True;L.new(br.outputs['Fac'],b.inputs['Height']);L.new(b.outputs['Normal'],bs.inputs['Normal']);return m

def level(y):return -.020+.015*min(1.,(y-YMIN)/.5,(YMAX-y)/.5)
def apply(scene=None):
 s=scene or bpy.context.scene;assert bpy.data.collections.get(COL) is None
 safe=protected(s);assert TREE in safe and HEDGE in safe and len(safe)>60
 rows=[(y,*edge(s,y)) for y in sorted(set([YMIN,YMIN+.25,YMIN+.5,YMAX-.5,YMAX-.25,YMAX]+[YMIN+(YMAX-YMIN)*j/67 for j in range(68)]))]
 pre=0
 # Every .25m row and up to .5m across, including road edge and midpoint.
 for (y,a,z),(yy,aa,zz) in zip(rows,rows[1:]):
  for t in (.25,.75):
   py=y+(yy-y)*t;pa=a+(aa-a)*t;assert XMAX-pa>7.
   for j in range(math.ceil((XMAX-pa)/.42)+1):
    x=pa+(XMAX-pa)*j/math.ceil((XMAX-pa)/.42);h=ray(s,x,py)
    assert objname(h)==TERRAIN and abs(h[1].z+.02)<.006,(x,py,objname(h),h[1].z if h[0] else None);pre+=1
 c=bpy.data.collections.new(COL);s.collection.children.link(c);c['原几何签名']=json.dumps(safe,ensure_ascii=False,sort_keys=True);c['实际路缘截面']=json.dumps(rows);c['原裸地支撑数']=pre
 vs=[];fs=[]
 for y,a,z in rows:
  f=level(y);vs.extend(((a,y,BOT),(XMAX,y,BOT),(XMAX,y,f),(a+.70,y,f),(a,y,z)))
 for i in range(len(rows)-1):
  for k in range(5):fs.append((5*i+k,5*i+(k+1)%5,5*(i+1)+(k+1)%5,5*(i+1)+k))
 fs.extend([tuple(reversed(range(5))),tuple(5*(len(rows)-1)+k for k in range(5))]);m=bpy.data.meshes.new(NAME);m.from_pydata(vs,[],fs);m.update();bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(m);bm.free()
 uv=m.uv_layers.new(name='米制错缝石板')
 for p in m.polygons:
  for i in p.loop_indices:
   v=m.vertices[m.loops[i].vertex_index].co;uv.data[i].uv=(v.x,v.y)
 o=bpy.data.objects.new(NAME,m);c.objects.link(o);m.materials.append(material());o['证据']='校方002/b、003/r、004/l；固定硬铺面，不猜车位、树种或停车管理规则；不做与原北侧车道冲突的圆弧草缘。';o['范围']='仅西侧原路至现有照片西草缘前的保守硬地；未核墙侧草带、楼门与车位线均保持原样。'
 c['面积㎡']=sum((yy-y)*(XMAX-(a+aa)/2) for (y,a,z),(yy,aa,zz) in zip(rows,rows[1:]));bpy.context.view_layer.update();return check(s)

def check(scene=None):
 s=scene or bpy.context.scene;c=bpy.data.collections[COL];o=s.objects[NAME];assert protected(s)==json.loads(c['原几何签名']);assert o.type=='MESH' and len(o.data.uv_layers)==1
 bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges);bm.free();rows=json.loads(c['实际路缘截面']);n=0
 for (y,a,z),(yy,aa,zz) in zip(rows,rows[1:]):
  py=(y+yy)*.5;pa=(a+aa)*.5;pz=(z+zz)*.5;f=level(py)
  for dx in (.015,.3,.695,1.,2.0,3.5,5.0,6.5,XMAX-pa-.02):
   h=ray(s,pa+dx,py);exp=pz+(f-pz)*min(dx/.70,1.)
   assert objname(h)==NAME and abs(h[1].z-exp)<.005,(pa+dx,py,objname(h),h[1].z if h[0] else None,exp);n+=1
  h=ray(s,pa-.045,py);assert objname(h)==ROAD and abs(h[1].z-pz)<.005,(py,objname(h));n+=1
  h=ray(s,XMAX+.05,py);assert objname(h)==TERRAIN,(py,objname(h));n+=1
 print('B016 west paving:',round(c['面积㎡'],2),'sqm',len(rows),'sections',n,'surface/road/untouched east probes',c['原裸地支撑数'],'original support',len(protected(s)),'unchanged meshes');return n
