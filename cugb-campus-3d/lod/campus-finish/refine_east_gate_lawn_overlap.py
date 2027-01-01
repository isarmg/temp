"""Remove only the old exposed paver/lawn planar overlap; retain original paver mesh as an archive."""
import bpy
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
from mathutils.bvhtree import BVHTree

MAIN='东门临街广场 · 主石板平台'
ARCHIVE=MAIN+'（历史未裁网格）'
COL='东门草岛边缘 · 平台重叠修复历史'
LAWN=('校门内绿岛 · 1','校门内绿岛 · 2')
LEGACY=('门前下层踏步 · 深色石鼻','门前下层铺面','门前上层踏步 · 深色石鼻','门前上层灰石铺地')
Z=.338
SOURCE='校方全景061/r、061/l、033/b、029侧向，2026-04-18地球日原图：草岛缘与门前石坪分别连续，现有草轮廓不变；只裁旧平台压盖部分。'

def area(poly):
 # Shift origin for numerical conditioning.
 o=poly[0];p=[Vector(v)-Vector(o) for v in poly]
 return .5*sum(a.x*b.y-b.x*a.y for a,b in zip(p,p[1:]+p[:1]))

def perimeter(o):
 links={};edges={}
 for p in o.data.polygons:
  for e in p.edge_keys:
   k=tuple(sorted(e));edges[k]=edges.get(k,0)+1
 for (a,b),v in edges.items():
  if v==1:links.setdefault(a,[]).append(b);links.setdefault(b,[]).append(a)
 assert links and all(len(v)==2 for v in links.values()),o.name
 start=min(links);chain=[start];prev=start;nxt=links[start][0]
 while nxt!=start:
  assert nxt not in chain;chain.append(nxt);prev,nxt=nxt,next(q for q in links[nxt] if q!=prev)
 assert len(chain)==len(links)
 out=[(o.matrix_world@o.data.vertices[i].co).to_2d() for i in chain]
 return out if area(out)>0 else out[::-1]

def partition(soil,lawns):
 # CDT membership identifies *intersection* polygons even when their edges cross.
 off=Vector((500,10));verts=[];edges=[];faces=[]
 for p in (soil,*lawns):
  ids=list(range(len(verts),len(verts)+len(p)));verts.extend([v-off for v in p]);edges.extend(zip(ids,ids[1:]+ids[:1]));faces.append(ids)
 vs,_,fs,_,_,ms=delaunay_2d_cdt(verts,edges,faces,1,1e-6)
 vs=[v+off for v in vs];keep=[];removed=[[],[]]
 for f,m in zip(fs,ms):
  if 0 not in m:continue
  if 1 in m:removed[0].append(f)
  elif 2 in m:removed[1].append(f)
  else:keep.append(f)
 def aa(gs):return sum(abs(area([vs[i] for i in f])) for f in gs)
 assert keep and all(removed)
 assert abs(aa(keep)+sum(aa(q) for q in removed)-area(soil))<.02
 return vs,keep,removed,(aa(keep),aa(removed[0]),aa(removed[1]))

def bvh(vs,fs,z=Z):
 return BVHTree.FromPolygons([(v.x,v.y,z) for v in vs],fs,all_triangles=True)

def meshbvh(o):return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(f.vertices) for f in o.data.polygons])

def hit(b,x,y):return b.ray_cast((x,y,Z+1),(0,0,-1),2)[0]

def feet(scene,keep,removed):
 # All original fourteen column feet (56 lower-base corners) and both sets of seven grille feet.
 probes=[]
 for n in ('南翼柱脚石','北翼柱脚石'):
  o=scene.objects[n];w=[o.matrix_world@v.co for v in o.data.vertices];z=min(v.z for v in w)
  lower=[v for v in w if abs(v.z-z)<.002];assert len(lower)==28
  probes.extend(v.to_2d() for v in lower)
 # Preserve old platform support for actual fixed grilles; no movement to any fence.
 for c in ('东门 · 南弧翼后固定浅灰栅','东门 · 北弧翼后固定浅灰栅'):
  for o in bpy.data.collections[c].objects:
   if '脚座' not in o.name:continue
   vv=[o.matrix_world@v.co for v in o.data.vertices]
   # Grouped socket mesh has disconnected physical pads; sample each, not just overall centroid.
   adj=[[] for _ in vv]
   for e in o.data.edges:
    a,b=e.vertices;adj[a].append(b);adj[b].append(a)
   remain=set(range(len(vv)));n=0
   while remain:
    i=remain.pop();stack=[i];ids=[i]
    while stack:
     for q in adj[stack.pop()]:
      if q in remain:remain.remove(q);stack.append(q);ids.append(q)
    probes.append(Vector((sum(vv[i].x for i in ids)/len(ids),sum(vv[i].y for i in ids)/len(ids))));n+=1
   assert n==7,(o.name,n)
 for p in probes:
  assert hit(keep,*p) is not None and hit(removed,*p) is None,(p,'protected gate feet')
 # Preserve the central walking entrance along the existing stone surface.
 for x in (506.,510.,515.,519.,520.):
  for y in (9.,11.87,14.):
   assert hit(keep,x,y) is not None and hit(removed,x,y) is None
 return len(probes),15

def make_checks(scene,source):
 soil=perimeter(source);lawns=[perimeter(scene.objects[n]) for n in LAWN]
 vs,keep,removed,areas=partition(soil,lawns)
 kb=bvh(vs,keep);rb=bvh(vs,removed[0]+removed[1]);ft,portal=feet(scene,kb,rb)
 return vs,keep,removed,areas,ft,portal

def apply_east_gate_lawn_overlap(scene,parent):
 if bpy.data.collections.get(COL):return check_east_gate_lawn_overlap(scene)
 source=scene.objects[MAIN];assert not source.hide_render and all(abs((source.matrix_world@v.co).z-Z)<1e-5 for v in source.data.vertices)
 vs,keep,removed,areas,ft,portal=make_checks(scene,source)
 assert all(scene.objects[n].hide_render for n in LEGACY),'unverified visible legacy floor; do not suppress'
 c=bpy.data.collections.new(COL);parent.children.link(c);c['照片依据']=SOURCE
 # Restore same semantic name on corrected active platform so legacy support tests refer to real visible geometry.
 original_col=tuple(source.users_collection);source.name=ARCHIVE
 c.objects.link(source)
 for old in original_col:old.objects.unlink(source)
 source.hide_render=True;source.hide_viewport=True;source['历史原网格']='未修改旧8顶点平台，关闭显示；活动同名面为草岛差集。'
 for n in LEGACY:
  o=scene.objects[n];o.hide_viewport=True # persistent equivalent of earlier hide_set, not geometry deletion
 # Remove unused CDT verts to avoid extraneous disconnected edit vertices.
 used=sorted({i for f in keep for i in f});idx={i:j for j,i in enumerate(used)}
 vv=[(vs[i].x,vs[i].y,Z) for i in used];ff=[tuple(idx[i] for i in f) if area([vs[i] for i in f])>0 else tuple(idx[i] for i in reversed(f)) for f in keep]
 me=bpy.data.meshes.new(MAIN+' · 原边界扣草');me.from_pydata(vv,[],ff);me.update();me.materials.append(source.data.materials[0]);ob=bpy.data.objects.new(MAIN,me)
 for col in original_col:col.objects.link(ob)
 ob['修复范围']=SOURCE
 bpy.context.view_layer.update()
 return check_east_gate_lawn_overlap(scene)

def check_east_gate_lawn_overlap(scene):
 old=scene.objects[ARCHIVE];new=scene.objects[MAIN]
 assert old.hide_render and old.hide_viewport and old in bpy.data.collections[COL].objects.values()
 assert not new.hide_render and not new.hide_viewport and new.data.materials[0]==old.data.materials[0]
 for n in LEGACY:assert scene.objects[n].hide_render and scene.objects[n].hide_viewport
 vs,keep,removed,areas,ft,portal=make_checks(scene,old);nb=meshbvh(new);ob=meshbvh(old)
 assert abs(sum(f.area for f in new.data.polygons)-areas[0])<.02
 assert all(abs((new.matrix_world@v.co).z-Z)<1e-5 for v in new.data.vertices)
 # Native geometry ray tests at interior barycentric points: retained support and removed overlaps.
 kept=gone=0
 for fs,should in ((keep,True),(removed[0]+removed[1],False)):
  for f in fs:
   a,b,c=[vs[i] for i in f]
   if abs(area([a,b,c]))<.001:continue
   for w in ((.34,.33,.33),(.6,.2,.2),(.2,.6,.2),(.2,.2,.6)):
    p=a*w[0]+b*w[1]+c*w[2]
    assert hit(ob,*p) is not None
    assert (hit(nb,*p) is not None)==should,(p,should)
    if should:kept+=1
    else:gone+=1
 # True scene grass visibility on safe removed patch points. Do not count curb, trunk, stone, or shrub as bare grass.
 deps=bpy.context.evaluated_depsgraph_get();exposed=[0,0]
 for j,fs in enumerate(removed):
  gr=meshbvh(scene.objects[LAWN[j]])
  for f in fs:
   a,b,c=[vs[i] for i in f]
   for w in ((.34,.33,.33),(.6,.2,.2),(.2,.6,.2),(.2,.2,.6)):
    p=a*w[0]+b*w[1]+c*w[2];g=hit(gr,*p)
    if g is None:continue
    h,hp,_,_,o,_=scene.ray_cast(deps,Vector((p.x,p.y,.55)),Vector((0,0,-1)),distance=.8)
    if h and o.name==LAWN[j]:assert abs(hp.z-g.z)<.001;exposed[j]+=1
    elif h:assert o.name not in (MAIN,ARCHIVE,*LEGACY),(p,o.name,'oversurface still hides original grass')
  assert exposed[j]>=3,(j,exposed)
 return {'preserved_platform_m2':round(areas[0],3),'uncovered_north_lawn_m2':round(areas[1],3),'uncovered_south_lawn_m2':round(areas[2],3),'preserved_platform_rays':kept,'removed_overlap_rays':gone,'visible_lawn_rays':exposed,'protected_gate_feet_samples':ft,'central_portal_samples':portal,'hidden_legacy_viewport':len(LEGACY),'archive_original_platform':True}
