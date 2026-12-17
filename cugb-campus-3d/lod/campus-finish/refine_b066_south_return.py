"""B066: photo-confirmed south short return of its west glazing."""
import bpy
from mathutils import Vector
from refine_b066_west import CODE, KEY, S, material

MARK="B066西南玻璃返折"
REMOVED="B066南转角被取代窗片"
SCOPE="B066 · 西南角短玻璃及檐口返折"
LENGTH=3.14  # visual model approximation, not surveyed
A=Vector((*S,0))
T=Vector((172.141-S[0],204.840-S[1],0)).normalized()
N=Vector((T.y,-T.x,0))

def point(u,z,d):
    return A+u*T+d*N+Vector((0,0,z))

def obsolete(v):
    q=v-A
    return .002<q.dot(T)<LENGTH-.006 and -.135<q.dot(N)<.135 and -.05<=q.z<3.9

def apply_b066_south_return(scene,parent):
    root,=[o for o in scene.objects if o.get("档案编号")==CODE]
    assert root.get("地图ID")==KEY and not root.get(MARK)
    bpy.context.view_layer.update()
    old,=[o for o in root.children if "示意门窗" in o.name]
    src=old.data
    kept=[p for p in src.polygons if not obsolete(old.matrix_world@p.center)]
    removed=len(src.polygons)-len(kept)
    if removed:
        ids=sorted({i for p in kept for i in p.vertices})
        index={v:i for i,v in enumerate(ids)}
        mesh=bpy.data.meshes.new(src.name+" · 西南近角更新")
        mesh.from_pydata([src.vertices[i].co[:] for i in ids],[],[tuple(index[i] for i in p.vertices) for p in kept])
        mesh.update()
        for m in src.materials: mesh.materials.append(m)
        for p,q in zip(mesh.polygons,kept): p.material_index=q.material_index
        old.data=mesh
    root[REMOVED]=removed
    root[MARK]="6664836/l + 6664835/b · 仅近角玻璃、深檐及浅脚，不造门或后墙窗"
    col=bpy.data.collections.new(SCOPE);parent.children.link(col)
    col["约见进深_m"]=LENGTH
    def c(name,color):
        return bpy.data.materials.get("B066 · "+name) or material(name,color)
    glass=c("首层冷绿玻璃0",(.058,.110,.109))
    dark=c("深石墨雨檐",(.061,.071,.076))
    wood=c("格栅暖木0",(.46,.269,.111))
    inv=root.matrix_world.inverted()
    def batch(tag,items):
        verts,faces,mats,mids=[],[],[],[]
        for mat,u0,u1,z0,z1,d0,d1 in items:
            k=len(verts)
            for d in (d0,d1):
                verts.extend(inv@point(u,z,d) for u,z in ((u0,z0),(u1,z0),(u1,z1),(u0,z1)))
            for f in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):
                faces.append(tuple(k+i for i in f))
            if mat not in mats: mats.append(mat)
            mids.extend([mats.index(mat)]*6)
        me=bpy.data.meshes.new("B066南折 · "+tag);me.from_pydata(verts,[],faces);me.update()
        for m in mats: me.materials.append(m)
        for p,i in zip(me.polygons,mids): p.material_index=i
        o=bpy.data.objects.new(me.name,me);col.objects.link(o);o.parent=root
        o[MARK]=tag
    edges=(.024,1.09,2.08,LENGTH)
    batch("深绿固定玻璃",[(glass,x+.043,y-.043,.16,2.99,.032,.103) for x,y in zip(edges,edges[1:])])
    batch("窄框与底脚",[(dark,x-.015,x+.018,.115,3.05,.045,.145) for x in edges]
        +[(dark,.020,LENGTH,.040,.165,.022,.150),(dark,.020,LENGTH,2.96,3.068,.032,.142)])
    batch("木色檐口返折",[(dark,-.334,3.19,3.030,3.663,-.034,.346),
        (dark,-.189,3.19,3.62,3.858,-.034,.198),(wood,.019,3.167,3.235,3.606,.346,.369)])

def check_b066_south_return(scene):
    root,=[o for o in scene.objects if o.get("档案编号")==CODE]
    assert root.get("地图ID")==KEY and root.get(MARK)
    col=bpy.data.collections[SCOPE]
    assert len(col.objects)==3 and all(o.type=="MESH" and o.parent==root and o.library is None for o in col.objects)
    old,=[o for o in root.children if "示意门窗" in o.name]
    assert not any(obsolete(old.matrix_world@p.center) for p in old.data.polygons)
    dg=bpy.context.evaluated_depsgraph_get()
    rays=[(u,1.42,"深绿固定玻璃") for u in (.61,1.58,2.61)]+[(1.59,3.44,"木色檐口返折"),(1.60,.105,"窄框与底脚"),(4.50,1.40,None)]
    for u,z,tag in rays:
        hit,_,_,_,obj,_=scene.ray_cast(dg,point(u,z,.71),-N,distance=.86)
        assert hit and obj and obj.get(MARK)==tag,(u,z,tag,obj.name if obj else None)
        if tag is None: assert obj==root or obj.parent==root
    return {"editable_meshes":3,"positive_rays":5,"untouched_wall_ray":1,"replaced_rough_quads":root[REMOVED]}

