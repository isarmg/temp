"""B066 roof observed continuous shallow strip and two cross-date raised forms."""
import bpy,bmesh,json,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from check_b066_south_facade import controls as south_controls,check_b066_south_facade
from check_b066_east_facade import controls as east_controls,check_b066_east_facade
from check_b066_north_facade import controls as north_controls,check_b066_north_facade
from check_b066_west import check_b066_west
from check_b066_steel_truss import check_b066_steel_truss
from refine_b066_north_door import check_b066_north_door
from refine_b066_south_return import check_b066_south_return
COL='B066 · 屋面 | 实见窄覆面和两处凸体'
SRC='Wayback12718、49999、41468 同位独立影像：靠东贯长浅色窄覆面及西北、中西两处矩形凸体；视觉尺寸估配，非测绘。'
NW=Vector((141.953,260.583,0));NE=Vector((171.105,261.112,0));SW=Vector((142.998,204.311,0));SE=Vector((172.141,204.840,0));Z=15.24
W=(NE-NW).length;L=(SW-NW).length
# u west to east; v north to south. First long observed cover not interpreted as room.
FORMS=(('贯长窄覆面',.775,.50,2.30,50.55,.12),('西北矩形凸体',.365,.063,2.50,2.10,.57),('中西窄矩形凸体',.350,.422,1.20,2.55,.46))
def at(u,v,z):return NW.lerp(NE,u).lerp(SW.lerp(SE,u),v)+Vector((0,0,z))
def root(scene):
 o,=[o for o in scene.objects if o.get('档案编号')=='B066'];assert o['地图ID']=='w980542747'
 vs=[o.matrix_world@v.co for v in o.data.vertices]
 assert len(vs)==8 and abs(max(p.z for p in vs)-Z)<.0001 and abs(min(p.z for p in vs)+.027)<.0001
 for p in (NW,NE,SW,SE):assert min((p.xy-v.xy).length for v in vs)<.002
 return o
def sig(o):
 return hashlib.sha256(repr(([tuple(v.co) for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons],tuple(tuple(r) for r in o.matrix_world),tuple(m.name for m in o.data.materials),o.hide_render,o.hide_viewport)).encode()).hexdigest()
def mat(name,rgba):
 m=bpy.data.materials.new(name);m.diffuse_color=rgba;m.use_nodes=True;p=m.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=rgba;p.inputs['Roughness'].default_value=.82;return m
def box(c,o,params,side,top):
 label,u,v,w,l,h=params
 pts=[at(a,b,z) for z in (Z-.004,Z+h) for a,b in ((u-w/2/W,v-l/2/L),(u+w/2/W,v-l/2/L),(u+w/2/W,v+l/2/L),(u-w/2/W,v+l/2/L))]
 faces=((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))
 name='B066屋面实见 · '+label;m=bpy.data.meshes.new(name);m.from_pydata(pts,[],faces);m.materials.append(side);m.materials.append(top);m.polygons[1].material_index=1
 bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(m);bm.free();m.update()
 ob=bpy.data.objects.new(name,m);c.objects.link(ob);ob.parent=o;ob.matrix_parent_inverse=o.matrix_world.inverted();ob['实证']=SRC;return ob
def controls(s):return [south_controls(s),east_controls(s),north_controls(s)]
def old_checks(s,layers):
 return [check_b066_west(s,layers),check_b066_south_return(s),check_b066_north_door(s),check_b066_south_facade(s),check_b066_east_facade(s),check_b066_north_facade(s),check_b066_steel_truss(s)]
def apply(scene,layers,check_old=True):
 o=root(scene);assert COL not in bpy.data.collections
 c=bpy.data.collections.new(COL);scene.collection.children.link(c);c['来源']=SRC;c['原体签名']=sig(o);c['原独立校验探针']=json.dumps(controls(scene),ensure_ascii=False)
 pale=mat('B066屋面 · 浅灰覆面',(.65,.66,.61,1));side=mat('B066屋面 · 中灰侧面',(.43,.45,.43,1))
 for f in FORMS:box(c,o,f,side,pale)
 bpy.context.view_layer.update();return check(scene,layers,check_old=check_old)
def check(scene,layers,check_old=True):
 o=root(scene);c=bpy.data.collections[COL];assert sig(o)==c['原体签名'] and len(c.objects)==len(FORMS)
 bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();bvh=BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons])
 n=0;actual=0
 for label,u,v,w,l,h in FORMS:
  ob,=[a for a in c.objects if a.name.endswith(label)];assert ob.parent==o and not ob.hide_render and not ob.hide_get()
  bm=bmesh.new();bm.from_mesh(ob.data);assert len(bm.verts)==8 and len(bm.faces)==6 and all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0;bm.free()
  mesh=BVHTree.FromPolygons([ob.matrix_world@v.co for v in ob.data.vertices],[tuple(p.vertices) for p in ob.data.polygons])
  for a in (-.45,-.25,0,.25,.45):
   for b in (-.45,-.25,0,.25,.45):
    x=u+a*w/W;y=v+b*l/L
    p=at(x,y,Z+h+.10);q,_,_,_=mesh.ray_cast(p,Vector((0,0,-1)),.18);g,_,_,_=bvh.ray_cast(at(x,y,Z+.08),Vector((0,0,-1)),.12)
    assert q is not None and g is not None and abs(q.z-Z-h)<.001 and abs(g.z-Z)<.001,(label,a,b)
    n+=2
    hit,r,_,_,target,_=scene.ray_cast(dg,p,Vector((0,0,-1)),distance=.18)
    assert hit and target==ob and abs(r.z-Z-h)<.001,(label,a,b,target.name if hit else None)
    actual+=1
 # The original roof is retained; sample exposed portions below the archival roof number.
 oldsurf=0
 for u in (.05,.15,.25,.45,.54,.64,.88,.955):
  for v in (.12,.23,.37,.52,.66,.79,.91):
   if any(abs(u-a)<=w/2/W+.01 and abs(v-b)<=l/2/L+.01 for _,a,b,w,l,_ in FORMS):continue
   hit,q,_,_,ob,_=scene.ray_cast(dg,at(u,v,Z+.065),Vector((0,0,-1)),distance=.10)
   assert hit and ob==o and abs(q.z-Z)<.001,(u,v,ob.name if hit else None)
   oldsurf+=1
 # Historical roof-control rays remain exactly the same when the added reversible
 # collection is temporarily hidden. Current changed rays must hit just new meshes.
 original=json.loads(c['原独立校验探针']);current=controls(scene)
 changed=0;protected=0
 for prior,now in zip(original,current):
  assert len(prior)==len(now)
  for a,b in zip(prior,now):
   if a==b:protected+=1;continue
   assert a is not None and b is not None and a[0]==o.name and b[0] in c.objects,(a,b)
   assert abs(a[1][0]-b[1][0])<.0002 and abs(a[1][1]-b[1][1])<.0002 and b[1][2]>Z,(a,b)
   changed+=1
 try:
  for ob in c.objects:ob.hide_set(True);ob.hide_render=True
  bpy.context.view_layer.update();assert controls(scene)==original
 finally:
  for ob in c.objects:ob.hide_set(False);ob.hide_render=False
  bpy.context.view_layer.update()
 assert controls(scene)==current
 # The inherited facade checks continue on the new state rather than the rollback.
 prior=old_checks(scene,layers) if check_old else "separate canonical legacy checks required"
 return {'closed_roof_objects':len(c.objects),'new_mesh_and_root_bvh_rays':n,'new_scene_rays':actual,'exposed_old_roof_scene_rays':oldsurf,'protected_old_scene_control_rays':protected,'exact_changed_roof_controls':changed,'historical_controls_restored':True,'old_B066_checks':prior}
