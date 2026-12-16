from mathutils import Vector
from refine_dorm18_support import PAD,FOOT,GROUND,extent

def check_dorm18_support(scene,scoped,full,*,before=False):
    ring=next(x["polygon"][0] for x in full["buildings"] if x["key"]=="w244249223")
    p=[Vector(v) for v in ring]
    root,=[x for x in scene.objects if x.get("档案编号")=="B013"]
    import bpy
    bpy.context.view_layer.update()
    deps=bpy.context.evaluated_depsgraph_get()
    world=root.evaluated_get(deps)
    pts=[world.matrix_world@v.co for v in world.data.vertices]
    assert abs(max(v.z for v in pts)-55.68)<.003
    assert abs(min(v.z for v in pts)-.04)<.003
    def g(q,z=.015,dist=100.):
        h,v,_n,_i,o,_m=scene.ray_cast(deps,Vector((*q,z)),Vector((0,0,-1)),distance=dist)
        return ((o.name,round(v.z,5)) if h else (None,None))
    # Same points on exterior north/west, on both recess sides and across open courtyard.
    apron=[]
    for i in (0,3,4,5,6,7):
        a,b=p[i],p[(i+1)%8];d=(b-a).normalized();n=Vector((d.y,-d.x))
        for u in (.13,.28,.51,.73,.89):
            for dx in (.09,.42):
                apron.append(tuple(a.lerp(b,u)+dx*n))
    utest=[(x,y) for x in (-150,-146,-141,-136,-131) for y in (286,288,291,294,295)]
    a,b=p[1],p[2];d=(b-a).normalized();south=Vector((d.y,-d.x))
    controls=[tuple(a.lerp(b,u)+v*south) for u in (.08,.16,.24,.34,.43,.51,.63,.74,.88,.94)
              for v in (.22,.58,.78)]
    outside=[(-166,282),(-164,299),(-146,300),(-124,301),(-114.8,275),(-114.8,292),(-141.0,266)]
    got=[g(q) for q in apron+utest]
    unchanged=[list(g(q)) for q in controls+outside]
    assert all(o not in (PAD,FOOT) for o,z in unchanged)
    if before:
        assert sum(o is None for o,z in got)>=75,got
    else:
        assert all(o==PAD and abs(z-GROUND)<1e-4 for o,z in got),got
        # Independent hits on actual evaluated support, not nominal points from generator.
        floor=scene.objects[FOOT].evaluated_get(deps)
        inv=floor.matrix_world.inverted()
        for i in (0,3,4,5,6,7):
            a,b=p[i],p[(i+1)%8];d=(b-a).normalized();n=Vector((d.y,-d.x))
            for u in (.11,.32,.5,.72,.91):
                v=a.lerp(b,u)-.024*n
                h,k,*_=floor.ray_cast(inv@Vector((*v,.14)),Vector((0,0,-1)))
                assert h and abs((floor.matrix_world@k).z-.045)<.0001
                assert g(v,-.043)[0]==PAD
        line=lambda y:scoped["scope"]["boundary_x_at_y_zero_m"]+scoped["scope"]["x_per_y_slope"]*y
        for y in (273,278,283,289,294):
            assert g((line(y)-.08,y))[0]==PAD
            o,z=g((line(y)+.19,y));assert o not in (PAD,FOOT,None) and abs(z-GROUND)<.01,(y,o,z)
    return dict(approach_court_samples=len(got),voids=sum(z is None for o,z in got),
                unchanged_control_rays=unchanged,footings=0 if before else 30,
                east_join=0 if before else 10,footprint_ring=[list(v) for v in ring],
                shell_eave_z=round(max(v.z for v in pts),3))
