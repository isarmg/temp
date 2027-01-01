"""B016 existing east access: stone pavement and smooth immutable old road seam."""
import bpy,bmesh,math,json
from refine_library_east_planters import world,ray,sig,check as check_beds,COL as BEDS
COL='B016 · 图书馆 | 东侧连续浅灰石板通行带'
NAME='B016东铺面 · 侧门外石板通行带'
ROAD=('residential · w437731465','residential · w627111140')
TERRAIN='OSM 校园地表'
YMIN,YMAX=-26.0,-5.25
BOT=-.026; FLAT=-.005

def objname(h):return h[4].name if h[0] else None
def protected(s):
 return {o.name:sig(o) for o in s.objects if o.type=='MESH' and (o.name.startswith(('B016东 · ','B016东花床 · ')) or o.name in (*ROAD,TERRAIN,'自然分枝树干'))}
def left(y):
 if -11.95<=y<=-8.65:return 2.135
 if -12.35<y<-11.95:return 1.63+(2.135-1.63)*(y+12.35)/.4
 if -8.65<y<-8.32:return 2.135-(2.135-1.63)*(y+8.65)/.33
 return 1.63

def road_edge(s,y):
 lo,hi=4.7,7.1;assert objname(ray(s,lo,y))==TERRAIN and objname(ray(s,hi,y)) in ROAD,(y,objname(ray(s,lo,y)),objname(ray(s,hi,y)))
 for _ in range(15):
  m=(lo+hi)/2;h=ray(s,m,y);n=objname(h)
  if n==TERRAIN:lo=m
  elif n in ROAD:hi=m
  else:raise AssertionError((y,m,n))
 h=ray(s,hi+.007,y);return hi,h[1].z

def sections(s):
 ys=sorted(set([YMIN,YMAX,-12.35,-11.95,-8.65,-8.32]+[YMIN+(YMAX-YMIN)*j/110 for j in range(111)]))
 return [(y,left(y),e-.018,z) for y in ys for e,z in [road_edge(s,y)]]

def material():
 m=bpy.data.materials.new(NAME);m.diffuse_color=(.47,.46,.43,1);m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;bs=N.get('Principled BSDF');bs.inputs['Roughness'].default_value=.86
 uv=N.new('ShaderNodeTexCoord');br=N.new('ShaderNodeTexBrick');br.offset=0;br.squash=1;br.inputs['Scale'].default_value=1;br.inputs['Brick Width'].default_value=.67;br.inputs['Row Height'].default_value=.67;br.inputs['Mortar Size'].default_value=.0035;br.inputs['Mortar Smooth'].default_value=.0006;br.inputs['Color1'].default_value=(.38,.375,.35,1);br.inputs['Color2'].default_value=(.53,.52,.49,1);br.inputs['Mortar'].default_value=(.24,.23,.21,1)
 L.new(uv.outputs['UV'],br.inputs['Vector']);L.new(br.outputs['Color'],bs.inputs['Base Color']);b=N.new('ShaderNodeBump');b.inputs['Strength'].default_value=.20;b.inputs['Distance'].default_value=.007;b.invert=True;L.new(br.outputs['Fac'],b.inputs['Height']);L.new(b.outputs['Normal'],bs.inputs['Normal']);return m

def apply(scene=None):
 s=scene or bpy.context.scene;assert bpy.data.collections.get(COL) is None and bpy.data.collections.get(BEDS)
 check_beds(s);safe=protected(s);assert len(safe)>55
 c=bpy.data.collections.new(COL);s.collection.children.link(c);c['旧网格']=json.dumps(safe,sort_keys=True,ensure_ascii=False)
 rows=sections(s);c['截面']=json.dumps(rows)
 # Verify every segment midpoint before adding, including edge, not only cross sections.
 pre=0
 for (y,a,b,z),(yy,aa,bb,zz) in zip(rows,rows[1:]):
  for t in (.15,.5,.85):
   py=y+(yy-y)*t;pa=a+(aa-a)*t;pb=b+(bb-b)*t
   assert pb-pa>3.0
   for f in (.015,.13,.33,.55,.77,.96,.997):
    d=pa+(pb-pa)*f;h=ray(s,d,py);assert objname(h)==TERRAIN,(d,py,objname(h));pre+=1
 c['原地支撑数']=pre
 vs=[];uvs=[];faces=[]
 for y,a,b,z in rows:
  # World heights converted to frame-local z (B016 root .04m).
  for d,wz in ((a,BOT),(b,BOT),(b,z),(b-.65,FLAT),(a,FLAT)):
   vs.append(world(s,d,y,wz-.04));uvs.append((d,y))
 for i in range(len(rows)-1):
  for k in range(5):faces.append((5*i+k,5*i+(k+1)%5,5*(i+1)+(k+1)%5,5*(i+1)+k))
 faces.extend([tuple(reversed(range(5))),tuple(5*(len(rows)-1)+j for j in range(5))]);m=bpy.data.meshes.new(NAME);m.from_pydata(vs,[],faces);m.update()
 bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(m);bm.free();uv=m.uv_layers.new(name='米制石板');
 for p in m.polygons:
  for j in p.loop_indices:uv.data[j].uv=uvs[m.loops[j].vertex_index]
 o=bpy.data.objects.new(NAME,m);c.objects.link(o);m.materials.append(material());o['范围']='只恢复图书馆东南翼侧门外连续石板，原道路和门阶、花床完全保留；石缝为材质无碎片。';o['接道路']='外缘逐截沿原GIS道路实际网格拟合，保留0.018m施工缝，0.65m软坡接近原路面高程。'
 bpy.context.view_layer.update();return check(s)
def check(scene=None):
 s=scene or bpy.context.scene;c=bpy.data.collections[COL];o=s.objects[NAME];assert protected(s)==json.loads(c['旧网格'])
 bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges);bm.free();assert len(o.data.uv_layers)==1
 rows=json.loads(c['截面']);count=0
 for (y,a,b,z),(yy,aa,bb,zz) in zip(rows,rows[1:]):
  py=(y+yy)/2;pa=(a+aa)/2;pb=(b+bb)/2;pz=(z+zz)/2
  assert pb-pa>3.0
  for f in (.02,.2,.5,.9,.995):
   d=pa+(pb-pa)*f;h=ray(s,d,py);expected=FLAT if d<=pb-.65 else FLAT+(pz-FLAT)*(d-pb+.65)/.65
   assert objname(h)==NAME and abs(h[1].z-expected)<.007,(d,py,objname(h));count+=1
  h=ray(s,pb+.045,py);assert objname(h) in ROAD and abs(h[1].z-pz)<.005,(pb,py,objname(h));count+=1
 check_beds(s);print('B016 east paving',count,'pavement/seam probes,',c['原地支撑数'],'original support,',len(protected(s)),'unchanged');return count
