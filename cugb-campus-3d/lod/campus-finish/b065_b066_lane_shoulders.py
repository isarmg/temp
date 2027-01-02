"""Grey/cream stone shoulders of B065 north – B066 south public lane."""
import bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from dorm17_west_path import mat
from refine_b066_south_facade import A,B,point
from dorm17_north_apron import clip
COL="校史馆北巷 · 两侧石铺面"
SOUTH="校史馆北巷 · 南灰石带"
NORTH="校史馆北巷 · 北暖灰石带"
ROAD="service · w980542748"
GROUND="OSM 校园地表"
X0,X1=143.7,160.1
SOURCE="校方独立058/b和082/l、081/r可辨巷内中央硬化路与两侧连续小矩形铺面；仅接实体两侧已证硬地，不替中央原路。"
def road_poly(data):return [tuple(v)for v in next(r for r in data["road_surfaces"]if r["key"]=="w980542748")["polygon"][0]]
def road_edges(p,x):
    ys=sorted(a[1]+(b[1]-a[1])*(x-a[0])/(b[0]-a[0])for a,b in zip(p,p[1:]+p[:1])if min(a[0],b[0])<=x<max(a[0],b[0]))
    assert len(ys)==2
    return ys
def facade_south(x):
    # south side of the lane = north face B065, retain its actual wall skin.
    return 195.684+(x-140.322)*(196.29-195.684)/(160.552-140.322)+.20
def facade_north(x):
    wall=A.y+(x-A.x)*(B.y-A.y)/(B.x-A.x)
    # Leave the real B066 door threshold untouched; doorway projection is
    # actual minimum Y203.6928. Short tapered notches at its ends.
    if 147.35<=x<=150.40:return min(wall-.24,203.665)
    if 147.05<x<147.35:return (wall-.24)*(147.35-x)/.30+203.665*(x-147.05)/.30
    if 150.40<x<150.70:return (wall-.24)*(x-150.40)/.30+203.665*(150.70-x)/.30
    return wall-.24
def bounds(p,x,side):
    s,n=road_edges(p,x)
    # 4 mm overlap at original road edge, top +.5mm to prevent coplanar.
    return (facade_south(x),s+.004) if side==SOUTH else(n-.004,facade_north(x))
def zroad(s):
    o=s.objects[ROAD];heights=[(o.matrix_world@v.co).z for v in o.data.vertices]
    assert max(heights)-min(heights)<1e-6 and abs(max(heights)-.04992)<1e-5
    return max(heights)
def probe(scene,x,y,n,h=None):
    found,co,_,_,o,_=scene.ray_cast(bpy.context.evaluated_depsgraph_get(),Vector((x,y,.30)),Vector((0,0,-1)),distance=.5)
    assert found and o.name==n and (h is None or abs(co.z-h)<1e-5),(x,y,n,o.name if o else None,co.z)
def bvh(o):return BVHTree.FromPolygons([o.matrix_world@q.co for q in o.data.vertices],[tuple(p.vertices)for p in o.data.polygons])
def at(b,x,y):return b.ray_cast(Vector((x,y,.30)),Vector((0,0,-1)),.5)[0]
def points(p,side):
    for x in (143.9,145.,146.7,147.7,149.,150.9,153.,156.,159.8):
        a,b=bounds(p,x,side)
        for t in (.12,.30,.5,.70,.88):yield x,a+(b-a)*t
def slab(col,name,p,side,z,m):
    xs=sorted({X0,145.,147.05,147.35,150.4,150.7,153.,156.,159.,X1,*[q[0]for q in p if X0<q[0]<X1]})
    n=len(xs);w=2*n
    v=[(x,y,h)for h in (-.027,z+.0005)for x in xs for y in bounds(p,x,side)]
    f=[]
    for i in range(n-1):
        a,b=2*i,2*i+2
        f.extend(((a,a+1,b+1,b),(a+w,b+w,b+1+w,a+1+w),(a,b,b+w,a+w),(a+1,a+1+w,b+1+w,b+1)))
    f.extend(((0,w,w+1,1),(w-2,w-1,2*w-1,2*w-2)))
    me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);me.update()
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
    o=bpy.data.objects.new(name,me);col.objects.link(o);o.data.materials.append(m);o["依据"]=SOURCE
    return o
def apply(scene,data):
    assert COL not in bpy.data.collections
    p=road_poly(data);z=zroad(scene)
    for side in (SOUTH,NORTH):
        for x,y in points(p,side):probe(scene,x,y,GROUND,-.020)
    # Full width central old service lane is not exchanged for guessed paving.
    for x in (144.,148.,152.,156.,160.):
        a,b=road_edges(p,x);probe(scene,x,(a+b)/2,ROAD,z)
    c=bpy.data.collections.new(COL);scene.collection.children.link(c);c["依据"]=SOURCE
    slab(c,SOUTH,p,SOUTH,z,mat("校史馆北巷 · 中性灰矩形石",(.49,.48,.46),(.32,.19)))
    slab(c,NORTH,p,NORTH,z,mat("校史馆北巷 · 浅暖灰矩形石",(.59,.57,.52),(.32,.19)))
    bpy.context.view_layer.update()
    return check(scene,data)
def check(scene,data):
    p=road_poly(data);z=zroad(scene);areas={};n=0
    assert {o.name for o in bpy.data.collections[COL].objects}=={NORTH,SOUTH}
    for side in (SOUTH,NORTH):
        o=scene.objects[side];bm=bmesh.new();bm.from_mesh(o.data)
        assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0;bm.free()
        areas[side]=round(sum(f.area*f.normal.z for f in o.data.polygons if f.normal.z>.99),4)
        b=bvh(o)
        for x,y in points(p,side):probe(scene,x,y,side,z+.0005);n+=1
        for x in (143.9,145.,148.,152.,156.,159.8):
            s,t=road_edges(p,x);assert at(b,x,(s+t)/2)is None
        # No geometry passes into either wall or below the actual doorway step.
        for x in (144.,148.9,152.,159.):
            y=facade_south(x)-.04 if side==SOUTH else facade_north(x)+.04
            assert at(b,x,y)is None
    for x in (144.,148.,152.,156.,160.):
        a,b=road_edges(p,x)
        for t in (.12,.5,.88):probe(scene,x,a+t*(b-a),ROAD,z);n+=1
    # Existing door step is explicitly outside and unaltered.
    old=scene.objects["B066 南 · 西门雨篷与踏面"]
    x,y,_=point(5.87,.64,.18)
    q=at(bvh(old),x,y)
    assert q is not None and abs(q.z-.036)<.0002
    assert at(bvh(scene.objects[NORTH]),x,y) is None
    return {"closed_solids":2,"new_and_old_scene_probes":n,"preserved_middle_road_probes":15,"outside_checks":20,"area_by_side":areas,"total_area_m2":round(sum(areas.values()),4)}
