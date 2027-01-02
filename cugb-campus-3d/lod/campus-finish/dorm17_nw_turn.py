"""Observed B021 northwest turning road stone continuity, preserve actual road."""
import bpy,bmesh
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
from mathutils.bvhtree import BVHTree
from dorm17_north_apron import PAVING,ROAD,clip
from dorm17_west_path import MAIN,old_poly,old_z,grass_outer,old_west
from dorm17_west_lawn import LAWN,CURB
COL="学17 · 西北转弯石铺面"
NAME="学17 · 西北转弯灰石路"
Y0,X1=314.85,48.5
SOURCE="校方095/r西路北向与独立091/b、091/f北院回望确认同一转弯通道灰矩形板；仅沿既有w544569993及西路接头范围估配，非测绘。"
def outline(data):
    p=[tuple(v) for v in old_poly(data)]
    q=clip(clip(p,1,Y0,True),0,X1,False)
    # Exact west-path join at Y0. Its eastern endpoint is wider than the
    # five-meter road template; taper just the last 1.20m beside the curb.
    assert abs(q[0][1]-Y0)<1e-8 and abs(q[-1][1]-Y0)<1e-8
    assert q[-2][1]>316.05
    q[0]=(q[0][0]+.004,Y0)
    a,b=q[-2],q[-1];y=316.05
    x=a[0]+(b[0]-a[0])*(y-a[1])/(b[1]-a[1])
    q[-1:]=[(x,y),(grass_outer(Y0)-.003,Y0)]
    return q
def bvh(o):return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(f.vertices)for f in o.data.polygons])
def hit(b,x,y):return b.ray_cast(Vector((x,y,.28)),Vector((0,0,-1)),.5)[0]
def road_points():
    return [(x,y)for y in (315.2,318.,322.,325.4)for x in (36.8,38.2,39.5)]+[(x,y)for x in (41.,44.,47.,48.45)for y in (324.8,326.1,328.5)]
def scene_probe(s,x,y,name,z=None):
    found,co,_,_,o,_=s.ray_cast(bpy.context.evaluated_depsgraph_get(),Vector((x,y,.38)),Vector((0,0,-1)),distance=.6)
    assert found and o.name==name and (z is None or abs(co.z-z)<1e-5),(name,x,y,o.name if o else None,co.z)
def apply(scene,data):
    for n in (PAVING,MAIN,ROAD,LAWN,CURB):assert n in scene.objects
    assert NAME not in scene.objects
    z=old_z(scene)
    # Pre-update verification of existing asphalt corridor; no building or
    # curb replacement justified by these public photographs.
    for x,y in road_points():scene_probe(scene,x,y,ROAD,z)
    poly=outline(data);n=len(poly);p=[Vector((x,y,z+.0005))for x,y in poly]
    v=[(x,y,h)for h in (z-.055,z+.0005) for x,y in poly];f=[]
    for tri in tessellate_polygon([p]):
        ids=tuple(q if isinstance(q,int)else p.index(q)for q in tri)
        a,b,c=(p[i]for i in ids)
        if (b-a).cross(c-a).z<0:ids=ids[::-1]
        f.extend((tuple(i+n for i in ids),ids[::-1]))
    f.extend((i,(i+1)%n,(i+1)%n+n,i+n)for i in range(n))
    m=bpy.data.meshes.new(NAME);m.from_pydata(v,[],f);m.update()
    bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(m);bm.free()
    c=bpy.data.collections.new(COL);scene.collection.children.link(c)
    o=bpy.data.objects.new(NAME,m);c.objects.link(o);m.materials.append(scene.objects[PAVING].data.materials[0]);o["依据"]=SOURCE
    bpy.context.view_layer.update()
    return check(scene,data)
def check(scene,data):
    o=scene.objects[NAME];z=old_z(scene);p=outline(data)
    bm=bmesh.new();bm.from_mesh(o.data)
    assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0
    bm.free();assert o.data.materials[0]==scene.objects[PAVING].data.materials[0]
    v=[o.matrix_world@q.co for q in o.data.vertices]
    assert len(v)==2*len(p)
    assert all(min((q-Vector((x,y,h))).length for q in v)<2e-5 for x,y in p for h in (z-.055,z+.0005))
    b=bvh(o);r=bvh(scene.objects[ROAD]);count=0
    for x,y in road_points():
        assert abs(hit(r,x,y).z-z)<1e-5
        scene_probe(scene,x,y,NAME,z+.0005);count+=1
    # both actual stone contacts and small taper beside western lawn.
    for x in (36.8,38.2,39.5):
        scene_probe(scene,x,314.83,MAIN);scene_probe(scene,x,314.87,NAME);count+=2
    for x in (41.1,41.5):scene_probe(scene,x,315.02,NAME);count+=1
    for y in (324.8,326.1,328.5):
        scene_probe(scene,48.47,y,NAME);scene_probe(scene,48.53,y,PAVING);count+=2
    # Negative samples outside conservative original route and actual old lawn.
    for x,y in ((34.9,321.),(34.9,326.2),(38.,329.3),(42.5,319.),(47.,321.),(50.,326.),(38.,314.7)):
        assert hit(b,x,y) is None
    scene_probe(scene,46.1,315.,LAWN);count+=1
    area=sum(f.area*f.normal.z for f in o.data.polygons if f.normal.z>.99)
    return {"closed_solids":1,"old_road_and_new_top_probes":len(road_points()),"new_joins_and_protected_scene_probes":count,"outside_unchanged_coverage":7,"nominal_area_m2":round(area,4)}
