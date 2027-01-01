"""B012 south west inner chimney casing; 2026 repaired two-face form, reversible predecessor."""
import bpy,bmesh,hashlib,json,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_dorm19_west_inner_upper import SCOPE,GLAZED_COLUMN,GLAZED_LEVELS,TAG,frame,root_of,window
from refine_dorm19_south_entry import Parts,mat
from check_dorm19_west_inner_upper import check_dorm19_west_inner_upper as old_check
COL='B012 · 2026南庭西内返 | 修缮后银色烟囱外包'
NAME='学19烟囱修缮 · '
OLD_PREFIX=('外端窄玻璃带贴楼榫面','外端窄玻璃带暗立边','外端逐格青蓝玻璃','外端青玻高格下金属梁','照片外端每格两道可见斜撑','斜撑贴立边短接','外端青玻末格上帽')
A,B=GLAZED_COLUMN
D0,D1=.136,1.95
SOURCE='2026-09-04后勤报道维修锅炉烟囱管道，官方314501前后原照，2023 076/u与075/r互证。相对定量两面构造，深度为保守视觉估配，非测绘。'
def old_objects():
 return [o for o in bpy.data.collections[SCOPE].objects if o.name.startswith(tuple(TAG+k for k in OLD_PREFIX))]
def sig(o):
 return hashlib.sha256(repr(([tuple(v.co) for v in o.data.vertices],[(tuple(p.vertices),p.material_index) for p in o.data.polygons],tuple(m.name for m in o.data.materials),tuple(tuple(r) for r in o.matrix_world))).encode()).hexdigest()
def make_mats():
 ms={k:mat(NAME+n,c,r,m) for k,n,c,r,m in (('silver','银灰亚光镀层','aeb6b5',.42,.60),('shade','回边银灰镀层','9da7a8',.47,.58),('black','深灰钢框','414849',.68,.30))}
 for k in ('silver','shade'):
  t=ms[k].node_tree;n=t.nodes;l=t.links;p=n.get('Principled BSDF')
  tex=n.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=13.0;tex.inputs['Detail'].default_value=2.2;tex.inputs['Roughness'].default_value=.63
  coords=n.new('ShaderNodeTexCoord');l.new(coords.outputs['Generated'],tex.inputs['Vector'])
  ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=.20;ramp.color_ramp.elements[0].color=(.36,.41,.42,1);ramp.color_ramp.elements[1].position=.80;ramp.color_ramp.elements[1].color=(.68,.71,.71,1)
  l.new(tex.outputs['Fac'],ramp.inputs['Fac']);l.new(ramp.outputs['Color'],p.inputs['Base Color'])
  bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.13;bump.inputs['Distance'].default_value=.001;l.new(tex.outputs['Fac'],bump.inputs['Height']);l.new(bump.outputs['Normal'],p.inputs['Normal'])
 return ms
def make(scene,r,f,c):
 g=Parts(f,c,r,make_mats())
 # Nine physically closed outer sections. Inner workings are not modeled.
 for i,(lo,hi) in enumerate(zip(GLAZED_LEVELS,GLAZED_LEVELS[1:]),1):
  n=NAME+'九层封套 %02d'%i
  g.box(n,'silver',A+.013,B-.013,D0,D1,lo+.012,hi-.021)
  # The photographed long silver side is the south-facing return, not a window.
  g.box(NAME+'南回边银灰覆皮 %02d'%i,'shade',A-.012,A+.012,D0+.015,D1-.012,lo+.017,hi-.026)
  # Two outside corner angles and back connection, and two face beams.
  for u in (A-.021,B+.021):
   g.box(NAME+'正向深色竖边','black',u-.032,u+.031,D1-.031,D1+.049,lo-.017,hi+.011)
   g.box(NAME+'回墙侧连接立边','black',u-.026,u+.027,D0-.018,D0+.058,lo-.017,hi+.011)
   g.box(NAME+'两侧水平围框','black',u-.032,u+.032,D0-.024,D1+.054,lo-.044,lo+.056)
  g.box(NAME+'正向层间横梁','black',A-.054,B+.054,D1-.026,D1+.053,lo-.044,lo+.056)
  # Previous and repaired photos show the paired diagonal brace rhythm.
  for offset,radius in ((0.,.032),(-.128,.025)):
   g.rod(NAME+'正面每格成对斜撑','black',(A+.063,D1+.036,hi-.14+offset),(B-.057,D1+.036,lo+.45+offset),radius,8)
   g.rod(NAME+'南侧逐格回墙斜撑','black',(A-.033,D0+.054,lo+.45+offset),(A-.033,D1-.057,hi-.14+offset),radius,8)
   # Attachment plate against the existing brick return, without cutting it.
   g.box(NAME+'南侧斜撑贴墙连接片','black',A-.060,A+.052,D0-.031,D0+.062,lo+.402+offset,lo+.498+offset)
 # Simple cap only where clearly visible at roof level; no chimney internals.
 g.box(NAME+'顶部银灰封帽','silver',A-.022,B+.022,D0,D1+.018,GLAZED_LEVELS[-1]-.077,GLAZED_LEVELS[-1]+.014)
 return g.flush()
def apply(scene,parent=None,layers=None):
 r=root_of(scene);f=frame(r);old=old_objects();assert COL not in bpy.data.collections and len(old)>=7
 c=bpy.data.collections.new(COL);(parent or scene.collection).children.link(c);c['来源']=SOURCE
 c['旧源及位姿签名']=json.dumps({o.name:sig(o) for o in old},ensure_ascii=False)
 assert all(not o.hide_render and not o.hide_get() for o in old)
 for o in old:o.hide_render=True;o.hide_set(True)
 make(scene,r,f,c);bpy.context.view_layer.update()
 return check(scene,layers)
def physical_intersections(scene,c,f):
    # Actual evaluated surfaces: only existing brick attachment plane and
    # the original upper end of the steel support are permitted contacts.
    dg=bpy.context.evaluated_depsgraph_get()
    def bb(vs):return tuple(min(v[i] for v in vs) for i in range(3)),tuple(max(v[i] for v in vs) for i in range(3))
    def hit(a,b):return all(a[0][i]<=b[1][i] and b[0][i]<=a[1][i] for i in range(3))
    def mesh(o):
        e=o.evaluated_get(dg);vs=[e.matrix_world@v.co for v in e.data.vertices];fs=[tuple(p.vertices) for p in e.data.polygons]
        if not vs or not fs:return None
        return BVHTree.FromPolygons(vs,fs),bb(vs),vs
    new=[mesh(o) for o in c.objects]
    scope=bb([p for t,b,vs in new for p in vs]);contacts={}
    candidates=0
    foot_prefixes=('接地的钢竖塔角柱','可见露钢塔前交叉斜件','露钢塔短侧向固定件','实景钢塔上接高青玻根','钢塔接回原墙的固定端')
    for o in scene.objects:
        if o in c.objects[:] or o.type!='MESH' or o.hide_render or o.hide_get():continue
        if not hit(scope,bb([o.matrix_world@Vector(p) for p in o.bound_box])):continue
        m=mesh(o)
        if not m:continue
        candidates+=1;t,b,vs=m
        count=sum(len(t.overlap(n)) for n,a,_ in new if hit(a,b))
        if not count:continue
        if o.name.startswith(TAG+'原主体上暖赭基皮'):
            assert max(f.local(p)[1] for p in vs)<.138,o.name
        elif o.name.startswith(tuple(TAG+x for x in foot_prefixes)):
            assert max(p.z for p in vs)<13.217,o.name
        else:raise AssertionError(('unexpected physical intersection',o.name,count))
        contacts[o.name]=count
    assert len(contacts)==6 and any(o.startswith(TAG+'原主体上暖赭基皮') for o in contacts)
    return {'actual_nearby_mesh_candidates':candidates,'only_wall_and_old_support_contacts':contacts}
def check(scene,layers=None):
 r=root_of(scene);f=frame(r);c=bpy.data.collections[COL];old=old_objects();ss=json.loads(c['旧源及位姿签名'])
 assert set(ss)=={o.name for o in old}
 assert all(sig(o)==ss[o.name] and o.hide_render and o.hide_get() for o in old)
 # Archive check runs unchanged original strict facade validation, then returns
 # to the repaired model. It is never reported as current visible panels.
 try:
  for o in c.objects:o.hide_render=True;o.hide_set(True)
  for o in old:o.hide_render=False;o.hide_set(False)
  bpy.context.view_layer.update();history=old_check(scene,layers)
 finally:
  for o in old:o.hide_render=True;o.hide_set(True)
  for o in c.objects:o.hide_render=False;o.hide_set(False)
  bpy.context.view_layer.update()
 dg=bpy.context.evaluated_depsgraph_get()
 for o in c.objects:
  assert o.type=='MESH' and o.parent==r and not o.hide_render and not o.hide_get()
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0,o.name;bm.free()
 # Scene first-hit rays from courtyard and southwest confirm the two distinct
 # faces with clear physical depth and all nine separate levels.
 def ray(a,b):
  d=b-a;ok,p,_,_,o,_=scene.ray_cast(dg,a,d.normalized(),distance=d.length)
  assert ok,(tuple(a),tuple(b));return o,f.local(p)
 front=side=diag=anchored=0
 for i,(lo,hi) in enumerate(zip(GLAZED_LEVELS,GLAZED_LEVELS[1:]),1):
  for u,z in ((A+.17,lo+.33),(B-.17,hi-.34),(A+.35,lo+.30),(B-.30,hi-.31)):
   o,p=ray(f.p(u,D1+.40,z),f.p(u,D0-.04,z))
   assert o.name.startswith(NAME+'九层封套') and abs(p[1]-D1)<.002,(i,o.name,p)
   front+=1
  for d,z in ((D0+.23,hi-.39),(D1-.20,lo+.38),(D0+.46,hi-.34),(D1-.42,lo+.35)):
   o,p=ray(f.p(A-.52,d,z),f.p(B+.05,d,z))
   assert o.name.startswith(NAME+'南回边银灰覆皮') and abs(p[0]-(A-.012))<.002,(i,o.name,p)
   side+=1
  for off in (0.,-.128):
   z=(hi-.14+lo+.45)*.5+off;u=(A+.063+B-.057)*.5;d=(D0+.054+D1-.057)*.5
   o,p=ray(f.p(u,D1+.25,z),f.p(u,D1-.02,z));assert o.name.startswith(NAME+'正面每格成对斜撑') and p[1]>D1
   o,p=ray(f.p(A-.25,d,z),f.p(A+.02,d,z));assert o.name.startswith(NAME+'南侧逐格回墙斜撑') and p[0]<A-.012
   diag+=2
  # Rear attachment reaches existing brick surface. Not a free-floating box.
  body=scene.objects[NAME+'九层封套 %02d'%i]
  for u in (A+.12,B-.12):
   origin=f.p(u,D0+.06,(lo+hi)*.5);end=f.p(u,D0-.18,(lo+hi)*.5)
   ev=r.evaluated_get(dg);hit,p,_,_=ev.ray_cast(ev.matrix_world.inverted()@origin,(ev.matrix_world.inverted().to_3x3()@(end-origin)).normalized(),distance=.30)
   # Actual outer brick skin (existing i8 base) is at .137; root core at .0.
   assert hit and abs(f.local(ev.matrix_world@p)[1])<.02,(i,u,p)
   anchored+=1
 # The unmodified neighbouring six old panes per tier remain exactly first-hit.
 adjacent=0
 for j in range(9):
  for i in range(6):
   a,b,l,h=window(i,j);u=(a+b)*.5;z=l+.40*(h-l)
   o,p=ray(f.p(u,.974,z),f.p(u,-.071,z))
   assert o.name.startswith(TAG+'后退安装的独立窗叶') and abs(p[1]-.497)<.002,(i,j,o.name,p)
   adjacent+=1
 collision=physical_intersections(scene,c,f)
 return {'physical_attachment_and_clearance':collision,'new_mesh_batches':len(c.objects),'archived_old_mesh_batches':len(old),'nine_current_metal_tiers':9,'current_front_panel_scene_rays':front,'current_return_panel_scene_rays':side,'current_brace_scene_rays':diag,'original_core_attach_probes':anchored,'adjacent_old_pane_rays':adjacent,'historical_west_inner_upper':history,'visual_nominal_depth_m':D1-D0,'visual_nominal_width_m':B-A}
