"""Evidence-bounded raised grey brick alley between B019 and B020."""
import bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_scope_correction import inside
from refine_grandstand_west_walk import sig,tree
from refine_teach12_frontage import ROAD as ROAD, south
COL='B019 · 教12西通道074灰砖铺面'
NAME='教12西侧 · 连接求真路灰砖通道'
GROUND='OSM 校园地表'
ROOT='B020 · 阶梯教室 · w299166888'
SOURCE='校方074/6664844/l实见教12西墙与阶梯教室东墙之间连续浅灰错缝砖路、近端求真路石缘；075/6664843/l另站证北园与相邻楼；保留已建北园与原道路，不补照片遮挡后段。尺寸为已有场景估配，非测绘。'
X0,X1,Y0=236.80,241.10,238.0
BOTTOM,TOP=-.025,.113
def rows(s):
 o=s.objects[ROAD];vs=[o.matrix_world@v.co for v in o.data.vertices]
 xs=sorted({v.x for v in vs if X0<v.x<X1}|{X0,X1})
 for x in xs:
  a=[]
  for e in o.data.edges:
   p,q=(vs[i] for i in e.vertices)
   if min(p.x,q.x)<=x<=max(p.x,q.x) and abs(p.x-q.x)>1e-7:
    a.append(p.y+(q.y-p.y)*(x-p.x)/(q.x-p.x))
  assert a and abs(min(a)-south(x))<.002,(x,a)
  yield x,min(a)
def geometry(s):
 v=[];f=[]
 for x,y in rows(s):v.extend(((x,Y0,BOTTOM),(x,y,BOTTOM),(x,Y0,TOP),(x,y,TOP)))
 for i in range(0,len(v)-4,4):f.extend(((i+2,i+6,i+7,i+3),(i,i+1,i+5,i+4),(i,i+4,i+6,i+2),(i+1,i+3,i+7,i+5)))
 i=len(v)-4;f.extend(((0,2,3,1),(i,i+1,i+3,i+2)))
 return v,f
def samples(s):
 for (x,a),(xx,b) in zip(list(rows(s)),list(rows(s))[1:]):
  for t in (.25,.75):
   px=x+(xx-x)*t;y=a+(b-a)*t
   for i in range(34):yield px,Y0+(y-Y0)*(i+.5)/34
def cast(s,dg,x,y):
 ok,p,_,_,o,_=s.ray_cast(dg,Vector((x,y,.25)),Vector((0,0,-1)),distance=.4)
 return o if ok else None,p if ok else None
def material():
 m=bpy.data.materials.new('教12西通道 · 灰青错缝砖');m.use_nodes=True;m.diffuse_color=(.43,.42,.39,1)
 n=m.node_tree.nodes;l=m.node_tree.links;p=n.get('Principled BSDF');p.inputs['Roughness'].default_value=.89
 g=n.new('ShaderNodeNewGeometry');b=n.new('ShaderNodeTexBrick');b.offset=.5;b.offset_frequency=2
 for k,v in {'Scale':1.,'Brick Width':.30,'Row Height':.20,'Mortar Size':.004,'Mortar Smooth':.0015,'Color1':(.385,.37,.345,1),'Color2':(.465,.45,.42,1),'Mortar':(.27,.26,.24,1)}.items():b.inputs[k].default_value=v
 l.new(g.outputs['Position'],b.inputs['Vector']);l.new(b.outputs['Color'],p.inputs['Base Color'])
 p2=n.new('ShaderNodeBump');p2.invert=True;p2.inputs['Strength'].default_value=.20;p2.inputs['Distance'].default_value=.003;l.new(b.outputs['Fac'],p2.inputs['Height']);l.new(p2.outputs['Normal'],p.inputs['Normal']);return m
def apply(s):
 assert COL not in bpy.data.collections
 dg=bpy.context.evaluated_depsgraph_get();n=0
 for x,y in samples(s):
  o,p=cast(s,dg,x,y);assert o==s.objects[GROUND] and abs(p.z+.02)<1e-4,(x,y,o and o.name,p);n+=1
 v,f=geometry(s);assert all(inside(q) for q in v)
 c=bpy.data.collections.new(COL);s.collection.children.link(c);c['依据']=SOURCE;c['原实际地表探针']=n
 for k in (GROUND,ROAD,ROOT):c['原签名·'+k]=sig(s.objects[k])
 m=bpy.data.meshes.new(NAME);m.from_pydata(v,[],f);m.update()
 bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(m);bm.free()
 o=bpy.data.objects.new(NAME,m);c.objects.link(o);o.data.materials.append(material());o['来源']=SOURCE
 bpy.context.view_layer.update();return check(s)
def check(s):
 c=bpy.data.collections[COL];o=c.objects[NAME];v,f=geometry(s)
 assert len(c.objects)==1 and len(o.data.vertices)==len(v) and len(o.data.polygons)==len(f) and o.visible_get()
 for q,p in zip(v,o.data.vertices):assert (o.matrix_world@p.co-Vector(q)).length<.00008 and inside(q)
 for k in (GROUND,ROAD,ROOT):assert c['原签名·'+k]==sig(s.objects[k]),k
 bm=bmesh.new();bm.from_mesh(o.data)
 try:assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0
 finally:bm.free()
 dg=bpy.context.evaluated_depsgraph_get();n=0
 for x,y in samples(s):
  h,p=cast(s,dg,x,y);assert h==o and abs(p.z-TOP)<.0001,(x,y,h and h.name,p);n+=1
 assert n==c['原实际地表探针']
 for i in range(14):
  x=X0+(X1-X0)*(i+.5)/14;y=south(x)
  h,p=cast(s,dg,x,y-.035);assert h==o and abs(p.z-TOP)<.00012
  h,p=cast(s,dg,x,y+.035);assert h==s.objects[ROAD] and abs(p.z-.052)<.0001,(x,h and h.name,p)
 for x in (X0-.05,X1+.05):
  for y in (238.3,244.,252.,260.,264.8):assert cast(s,dg,x,y)[0]!=o
 for x in (237.,239.,240.8):assert cast(s,dg,x,Y0-.05)[0]!=o
 new=tree(o,dg);lo=[min(p[k]for p in v)for k in range(3)];hi=[max(p[k]for p in v)for k in range(3)]
 near=0
 for old in s.objects:
  # Only buried terrain support and exact surveyed shared model road edge
  # are exempted; road contact is separately proved on both sides above.
  if old in (o,s.objects[GROUND],s.objects[ROAD]) or old.type!='MESH' or old.hide_render or not old.visible_get():continue
  bb=[old.matrix_world@Vector(q)for q in old.bound_box]
  if any(max(p[k]for p in bb)<lo[k] or min(p[k]for p in bb)>hi[k] for k in range(3)):continue
  assert not new.overlap(tree(old,dg)),old.name;near+=1
 r=list(rows(s));area=sum((xx-x)*((y+yy)/2-Y0)for (x,y),(xx,yy) in zip(r,r[1:]))
 return {'new_solids':1,'nominal_area_m2':round(area,3),'real_preexisting_rays':n,'real_new_rays':n,'actual_road_seam_rays':28,'outer_controls':13,'physical_bbox_pairs':near}
