"""Conservative, editable stone connector on the existing public road w544569993."""
import bpy,bmesh
from mathutils import Vector
from dorm17_west_path import old_poly,old_west,old_z,grass_outer,slab,MAIN as NORTH
from refine_b022_surface import FLOOR as SOUTH

COL="教工餐厅至学17 · 西路石铺连通段"
NAME="教餐—学17 · 连通灰石面"
Y0,Y1=271.6,280.
SOURCE="校方094/r及095/b独立站点同一路口见大块浅灰石板、草坪外侧通行面；与原教工餐厅及学17西路几何接头估配；非测绘。"

def boundaries(p,y):
    t=(y-Y0)/(Y1-Y0)
    # Ahead of the southern rounded lawn end, taper to its western edge
    # early rather than drawing stone underneath the existing curb.
    e=min(1.,(y-Y0)/(278.0-Y0))
    return ((1-t)*35.55+t*(old_west(p,Y1)+.004),
            (1-e)*44.1+e*(grass_outer(y)-.003))
def level(y,z):
    # Real southern stone end lies at old road height; northern module
    # is 0.5 mm above it. Transition gently on already paved corridor.
    t=(y-Y0)/(Y1-Y0)
    return z+.0002+.0003*t+.007*max(0,min(1,(y-Y0)/.6,(Y1-y)/.6))
def stone(scene):
    # Reuse the actual B022 light-gray stone shader; no new guessed line.
    return scene.objects[SOUTH].data.materials[0]

def apply(scene,data):
    assert NAME not in scene.objects
    for n in (SOUTH,NORTH):assert n in scene.objects
    p=old_poly(data);z=old_z(scene)
    dg=bpy.context.evaluated_depsgraph_get()
    for y in (272.2,274.5,277.,279.2):
        for x in (38.,39.,40.):
            hit,co,_,_,obj,_=scene.ray_cast(dg,Vector((x,y,.28)),Vector((0,0,-1)),distance=.5)
            assert hit and obj.name=="residential · w544569993" and abs(co.z-z)<1e-5,(x,y,obj.name if obj else None)
    c=bpy.data.collections.new(COL);scene.collection.children.link(c);c["依据"]=SOURCE
    ys=(Y0,Y0+.6,274.,276.,278.,Y1-.6,Y1)
    o=slab(c,NAME,ys,(lambda y:boundaries(p,y)[0],lambda y:boundaries(p,y)[1]),z-.055,[level(y,z)for y in ys],[stone(scene)],[0])
    o["依据"]=SOURCE;o["范围"]="仅原已铺西路两端之间8.4m空缺；保留所有原道路、草坪、入口和树木。"
    bpy.context.view_layer.update()
    return check(scene,data)

def check(scene,data):
    p=old_poly(data);z=old_z(scene);o=scene.objects[NAME]
    assert {q.name for q in bpy.data.collections[COL].objects}=={NAME}
    assert not o.hide_viewport and not o.hide_render and o.type=="MESH"
    bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0;bm.free()
    v=[o.matrix_world@q.co for q in o.data.vertices]
    assert abs(min(q.y for q in v)-Y0)<1e-5 and abs(max(q.y for q in v)-Y1)<1e-5
    assert o.data.materials[0] == stone(scene)
    assert all(abs(q.z-level(q.y,z))<2e-6 or abs(q.z-(z-.055))<2e-6 for q in v)
    assert all(q.x<=grass_outer(q.y)-.0028 for q in v if q.y>=278-1e-5)
    dg=bpy.context.evaluated_depsgraph_get()
    def probe(x,y,name,h=None):
        hit,co,_,_,obj,_=scene.ray_cast(dg,Vector((x,y,.28)),Vector((0,0,-1)),distance=.5)
        assert hit and obj.name==name and (h is None or abs(co.z-h)<.0008),(x,y,name,obj.name if obj else None,co.z)
    tests=0
    for y in (271.62,272.3,274.,276.,278.,279.2,279.98):
        l,r=boundaries(p,y)
        for t in (.15,.35,.5,.65,.85):
            probe(l+(r-l)*t,y,NAME,level(y,z));tests+=1
    for y,name in ((271.58,SOUTH),(280.02,NORTH)):
        for x in (37.5,39.,41.):
            probe(x,y,name);tests+=1
    # Old lawn to the east of the new path remains active.
    probe(46.1,282.,"学17楼西侧 · 狭长草坪");tests+=1
    area=sum(f.area*f.normal.z for f in o.data.polygons if f.normal.z>.99)
    return {"closed_solids":1,"probes_including_old_joins":tests,"length_m":Y1-Y0,"projected_area_m2":round(area,4)}
