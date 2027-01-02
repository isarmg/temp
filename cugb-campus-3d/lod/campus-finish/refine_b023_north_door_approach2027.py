"""B023 north tower east entrance: modest flat hard approach, not a replacement stair."""
import json,bmesh,bpy
import refine_b023_north_east_grass_2027 as g
from build_east_gate import noise_mat
COL='B023 · 北塔东基座102北门灰色步口'
P='B023102北门步口 · '
NAME=P+'连续灰色硬质通行面'
SRC='校方102/r北门阶/草坪可见，101/l独立机位支持道路及北端草坪布局。仅接既有模型北门阶与既有路面，范围名义，非测绘；不推定第二门或遮挡处。'
Y0,Y1=31.12,33.60
X0=27.200
TOP=g.RZ
def sections(s):
 road=g.bvh(s.objects[g.ROAD])
 return [(Y0+(Y1-Y0)*i/20,g.road_edge(road,Y0+(Y1-Y0)*i/20)-.008)for i in range(21)]
def old(s): return {o.name:g.signature(o)for o in g.protected(s) if not o.name.startswith(P)} | {o.name:g.signature(o)for o in s.objects if o.type=='MESH' and o.name.startswith(g.P)}
def line(s,d,x,y):
 return g.ray(s,d,x,y,z=.35,dist=.5)
def apply(s):
 assert COL not in bpy.data.collections and g.COL in bpy.data.collections
 bpy.context.window.scene=s;bpy.context.view_layer.update()
 d=bpy.context.evaluated_depsgraph_get();sec=sections(s)
 for y,r in sec:
  for x in (X0+.005,(X0+r)/2,r-.005):
   o,z=line(s,d,x,y);assert o.name==g.BASE and abs(z+.02)<.0003,(x,y,o.name,z)
  for x,n,h in ((X0-.025,g.STAIR,.221),(r+.04,g.ROAD,g.RZ)):
   o,z=line(s,d,x,y);assert o.name==n and abs(z-h)<.0003,(x,y,o.name,z)
 hist=old(s);grass=g.check(s)
 c=bpy.data.collections.new(COL);s.collection.children.link(c)
 c['依据']=SRC;c['旧件签名']=json.dumps(hist,ensure_ascii=False);c['草坪原检查']=json.dumps(grass,ensure_ascii=False)
 c['名义边界']=json.dumps(sec)
 m=noise_mat(P+'浅灰铺面','87877e','a3a39b',.9,5.0,125,.001)
 poly=[(X0,Y0),*[(r,y)for y,r in sec],(X0,Y1)]
 # Construct closed slab, no edits to either existing stair or road.
 n=len(poly);vs=[g.p(x,y,z)for z in (-.02,TOP)for x,y in poly]
 fs=[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n)for i in range(n)]
 me=bpy.data.meshes.new(NAME);me.from_pydata(vs,[],fs);me.update()
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
 o=bpy.data.objects.new(NAME,me);c.objects.link(o);me.materials.append(m);o['依据']=SRC
 bpy.context.view_layer.update()
 return check(s)
def check(s):
 c=s.collection.children[COL];assert len(c.objects)==1 and c.objects[NAME]
 hist=json.loads(c['旧件签名']);assert all(g.signature(s.objects[n])==v for n,v in hist.items())
 assert g.check(s)==json.loads(c['草坪原检查'])
 bpy.context.window.scene=s;bpy.context.view_layer.update()
 d=bpy.context.evaluated_depsgraph_get();sec=sections(s)
 assert all(abs(a-b)<.0002 and abs(y-y2)<1e-7 for (y,a),(y2,b)in zip(sec,json.loads(c['名义边界'])))
 count=0
 for y,r in sec[1:-1]:
  for x,n,h in ((X0+.01,NAME,TOP),((X0+r)/2,NAME,TOP),(r-.01,NAME,TOP),(X0-.025,g.STAIR,.221),(r+.04,g.ROAD,g.RZ)):
   o,z=line(s,d,x,y);assert o.name==n and abs(z-h)<.0003,(x,y,o.name,z)
   count+=1
 for y in (Y0-.03,Y1+.06,34.15):
  for x in (X0+.05,29,31):
   o,z=line(s,d,x,y);assert o.name==g.BASE and abs(z+.02)<.0003,(x,y,o.name,z);count+=1
 bm=bmesh.new();bm.from_mesh(c.objects[NAME].data)
 try:assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0
 finally:bm.free()
 return {'new_closed_meshes':1,'protected_old_meshes':len(hist),'approach_actual_BVH_probes':count,'near_entrance_width_m':Y1-Y0,'road_connected_nominal_area_m2':round(sum((b[0]-a[0])*((a[1]+b[1])/2-X0)for a,b in zip(sec,sec[1:])),4),'old_grass_checked':g.check(s)}
