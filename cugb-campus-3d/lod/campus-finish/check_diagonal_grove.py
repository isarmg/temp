"""Reopen checks for the physical tree geometry, active point masks and route."""
from collections import Counter
import math, bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_diagonal_grove import (GROUP,FLOOR,LIB,MASK,OLD,PLAN,existing,
    pclouds,old_signature,UP,_in_grove)

# Independent projections of the actual w437731458 centerline. Do not
# reinterpret automatic map renderer widths as surveyed widths.
AXIS=((394.0883,128.2167),(401.6035,116.8509),(422.0127,85.9659),
      (430.3047,73.4178),(467.2631,25.4179))
def to_axis(p):
    x,y=p[:2];d=1e3
    for (a,b),(c,f) in zip(AXIS,AXIS[1:]):
        u,v=c-a,f-b;t=max(0.,min(1.,((x-a)*u+(y-b)*v)/(u*u+v*v)))
        d=min(d,math.hypot(x-a-t*u,y-b-t*v))
    return d

def _bvh(objs):
    vs=[];fs=[]
    for ob in objs:
        n=len(vs);vs.extend(ob.matrix_world@v.co for v in ob.data.vertices)
        fs.extend(tuple(n+j for j in p.vertices) for p in ob.data.polygons)
    return BVHTree.FromPolygons(vs,fs,all_triangles=False)

def check_diagonal_grove(scene,data=None):
    c=bpy.data.collections[GROUP];lib=bpy.data.collections[LIB]
    v=scene.view_layers[0];v.update()
    assert len(lib.objects)==6 and len(c.objects)==56
    assert old_signature(scene)==c["原锚点和原叶点校验"]
    orig,more=existing(scene)
    assert all(o.hide_render and o.hide_get(view_layer=v) for _,_,_,o in orig)
    pots={ob.name for ob in pclouds(scene)}
    left=0;removed=0
    for name in pots:
        o=scene.objects[name];flags=o.data.attributes[MASK].data
        for pt,k in zip(o.data.vertices,flags):
            assert k.value!=_in_grove(o.matrix_world@pt.co)
            if k.value:left+=1
            else:removed+=1
    assert removed==6*98 and left==c["其他园保留原实例"]
    new={obj.name:obj for obj in c.objects if obj.get('原位树号')}
    assert len(new)==28 and len({o["原位树号"] for o in new.values()})==14
    counts=Counter();actual=0;offset=1000
    radius={ob.name:max(v.co.length for v in ob.data.vertices) for ob in lib.objects}
    for i in v.depsgraph.object_instances:
        if not i.is_instance or not i.parent:continue
        name=i.parent.original.name
        if name in pots:actual+=1
        elif name in new:
            counts[name]+=1
            m=i.matrix_world;offset=min(offset,to_axis(m.translation)-radius[i.object.original.name]*max(m.to_scale()))
    assert actual==left
    assert counts==Counter({k:len(o.data.vertices) for k,o in new.items()})
    assert sum(counts.values())==sum(c['每株枝簇']) and sum(counts.values())>=8000
    body=[o for o in c.objects if o.name not in new]
    assert all(not o.hide_render and not o.hide_get(view_layer=v) for o in c.objects)
    offset=min(offset,min(to_axis(o.matrix_world@p.co) for o in body for p in o.data.vertices))
    assert offset>4.2,offset
    turf=_bvh([scene.objects[FLOOR]])
    branches=_bvh(body)
    for p in [a for _,a,_,_ in orig]+[a for a,_,_,_ in more]:
        hit=turf.ray_cast((p.x,p.y,.40),-UP,.55)[0]
        assert hit and abs(hit.z-.024)<.0001
        root=branches.ray_cast((p.x,p.y,-.12),UP,.20)[0]
        assert root and root.z<hit.z
    nrays=0
    for a,b in zip(AXIS,AXIS[1:]):
        p=Vector((*a,0));q=Vector((*b,0))
        t=(q-p).normalized();side=t.cross(UP)
        for w in (-4.2,-3.15,-1.5,0.,1.5,3.15,4.2):
            for z in (.05,.5,1.6,2.5,4.5):
                assert branches.ray_cast(p+side*w+UP*z,t,(q-p).length)[0] is None
                nrays+=1
    return dict(original_anchors=len(orig)+len(more),spherical_crowns_replaced=len(orig),
          point_spheres_replaced=removed,other_original_active_points=left,collars_grounded=len(more),
          crown_forms={t:sum(o['冠型']==t for o in new.values())//2 for t in ('阔','展','锥')},
          sprigs=sum(counts.values()),min_diagonal_axis_distance_bound_m=round(offset,3),
          clear_line_samples=nrays,root_and_turf_tests=28)
