"""B008 documented south-wall lawn bands; preserve original door aprons and gray edge."""
import bpy,bmesh,hashlib,json,math
from mathutils import Vector
COL='教3南墙 · 门间实景低绿带';BASE='教3南墙 · 低草带';GROUND='OSM 校园地表'
A=Vector((436.571,150.182,0));Q=Vector((504.414,151.538,0));V=(Q-A).normalized();N=V.cross(Vector((0,0,1)));L=(Q-A).length
SPANS=((.35,5.03),(8.25,59.55));D0=.90;D1=3.66;H=.028;BOTTOM=-.021
PREFIX=('两院南侧入口','南侧原步道边带','南侧本地灰石路缘','南正立面（全景019）')
EXACT=(GROUND,'自然分枝树干','分段绿篱（非逐株定位）','路旁间断草带','树池地块')
def xyz(u,d,z):return A+V*u+N*d+Vector((0,0,z))
def sig(o):return hashlib.sha256(repr(([tuple(v.co) for v in o.data.vertices],[(tuple(p.vertices),p.material_index)for p in o.data.polygons],tuple(m.name for m in o.data.materials),tuple(tuple(r)for r in o.matrix_world),o.hide_render,o.hide_viewport)).encode()).hexdigest()
def anchors(s):
 o,=[o for o in s.objects if o.get('档案编号')=='B008'];return tuple(sorted(set(EXACT+(o.name,)+tuple(o.name for o in s.objects if o.type=='MESH' and o.name.startswith(PREFIX)))))
def ray(s,dg,u,d):
 h,p,_,_,o,_=s.ray_cast(dg,xyz(u,d,.35),Vector((0,0,-1)),distance=.5);assert h,(u,d);return o.name,p.z
def probes():
 for k,(a,b) in enumerate(SPANS,1):
  count=math.ceil((b-a)*5)
  for i in range(count):
   u=a+(b-a)*(i+.5)/count
   for j in range(5):yield k,u,D0+(D1-D0)*(j+.5)/5
def external(s,dg):
 out=[]
 for k,(a,b) in enumerate(SPANS,1):
  for i in range(math.ceil((b-a)*2)):
   u=a+(b-a)*(i+.5)/math.ceil((b-a)*2)
   for d in (D0-.055,D1+.025,4.21):
    n,z=ray(s,dg,u,d);out.append((n,round(z,5)))
 for f in (.098,.902):
  for du in (-.65,0,.65):
   for d in (1.0,2.0,3.2):
    n,z=ray(s,dg,L*f+du,d);assert n.startswith('两院南侧入口') and abs(z-.1825)<.003,(n,z);out.append((n,round(z,5)))
 return out
def material():
 m=bpy.data.materials.new('教3南草带 · 低矮深绿草面');m.diffuse_color=(.12,.22,.07,1);m.use_nodes=True
 n=m.node_tree.nodes;l=m.node_tree.links;p=n.get('Principled BSDF');p.inputs['Roughness'].default_value=.94
 g=n.new('ShaderNodeNewGeometry');t=n.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=35;t.inputs['Detail'].default_value=2;l.new(g.outputs['Position'],t.inputs['Vector']);r=n.new('ShaderNodeValToRGB');r.color_ramp.elements[0].color=(.06,.115,.025,1);r.color_ramp.elements[1].color=(.20,.30,.095,1);l.new(t.outputs['Fac'],r.inputs['Fac']);l.new(r.outputs['Color'],p.inputs['Base Color']);return m
def build(c,k,a,b,m):
 name=BASE+' '+str(k);vs=[tuple(xyz(u,d,z))for z in (BOTTOM,H)for u,d in ((a,D0),(b,D0),(b,D1),(a,D1))];fs=((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7));me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs);me.update();assert not me.validate();me.materials.append(m);bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));assert all(e.is_manifold for e in bm.edges)and bm.calc_volume(signed=True)>0;bm.to_mesh(me);bm.free();o=bpy.data.objects.new(name,me);c.objects.link(o);o['依据']='校方全景019/b+r及2022改造209133；原南墙与旧灰步道之间的可见低草带，只补两段、门前留空，不扩推外侧停车铺面。';return o
def apply(s):
 assert not bpy.data.collections.get(COL);ks=anchors(s);old={n:sig(s.objects[n])for n in ks};dg=bpy.context.evaluated_depsgraph_get();controls=external(s,dg);count=0
 for k,u,d in probes():
  n,z=ray(s,dg,u,d);assert n==GROUND and abs(z+.02)<.001,(k,u,d,n,z);count+=1
 c=bpy.data.collections.new(COL);s.collection.children.link(c);m=material()
 for k,(a,b) in enumerate(SPANS,1):build(c,k,a,b,m)
 c['原签名JSON']=json.dumps(old,ensure_ascii=False,sort_keys=True);c['原控制JSON']=json.dumps(controls,ensure_ascii=False);c['原裸地探点']=count;bpy.context.view_layer.update();return check(s)
def check(s):
 c=bpy.data.collections[COL];old=json.loads(c['原签名JSON']);ks=anchors(s);assert set(ks)==set(old)
 for n in ks:assert sig(s.objects[n])==old[n],n
 assert len(c.objects)==len(SPANS);vol=0
 for k,(a,b) in enumerate(SPANS,1):
  o=c.objects[BASE+' '+str(k)];bm=bmesh.new();bm.from_mesh(o.data);q=bm.calc_volume(signed=True);assert all(e.is_manifold for e in bm.edges)and abs(q-(b-a)*(D1-D0)*(H-BOTTOM))<.004;vol+=q;bm.free()
 dg=bpy.context.evaluated_depsgraph_get();count=0
 for k,u,d in probes():
  n,z=ray(s,dg,u,d);assert n==BASE+' '+str(k) and abs(z-H)<.001,(k,u,d,n,z);count+=1
 controls=external(s,dg);assert [list(q)for q in controls]==json.loads(c['原控制JSON']),[(i,a,b)for i,(a,b)in enumerate(zip(controls,json.loads(c['原控制JSON'])))if list(a)!=b][:12]
 return {'closed_meshes':len(SPANS),'lawn_m2':round(sum(b-a for a,b in SPANS)*(D1-D0),3),'volume_m3':round(vol,4),'old_signatures':len(ks),'before_ground':c['原裸地探点'],'new_surface_points':count,'old_door_edge_ground_controls':len(controls)}
