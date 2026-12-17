"""Check actual north wall surfaces, preserve existing door and other facades."""
from collections import Counter
from math import cos, pi
import json
from pathlib import Path
import sys

import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0,str(Path(__file__).resolve().parent))
import refine_b066_north_facade as p
from refine_b066_north_door import check_b066_north_door
from check_b066_east_facade import check_b066_east_facade
from check_b066_south_facade import _fingerprint


def check_b066_north_facade(scene):
    root,old=p.east.target(scene)
    col=bpy.data.collections[p.SCOPE]
    groups={o.get(p.MARK):o for o in col.objects}
    assert set(groups)==p.VIS and len(groups)==len(col.objects)
    vert,faces,owners=[],[],[]
    for tag,o in groups.items():
        assert o.type=="MESH" and o.parent==root and not o.modifiers and o.library is None
        assert not o.hide_get() and not o.hide_render
        bm=bmesh.new()
        try:
            bm.from_mesh(o.data)
            assert len(bm.faces) and all(e.is_manifold and e.is_contiguous for e in bm.edges),tag
            assert bm.calc_volume(signed=True)>.00002,tag
        finally:
            bm.free()
        k=len(vert)
        vert.extend(o.matrix_world@v.co for v in o.data.vertices)
        faces.extend(tuple(k+i for i in f.vertices) for f in o.data.polygons)
        owners.extend([o]*len(o.data.polygons))
    bvh=BVHTree.FromPolygons(vert,faces)
    dg=bpy.context.evaluated_depsgraph_get()
    probes=Counter()
    originals=p.template(old,dg)
    assert len(originals)==col["遮住的旧示意窗平面"]==30
    for u,z,d in originals:
        h,pt,_,_,owner,_=scene.ray_cast(dg,p.point(u,z,1),-p.N,distance=1.05)
        assert h and owner.get(p.MARK)==p.SKIN,(u,z,owner.name if owner else None)
        assert (pt-p.point(u,z)).dot(p.N)>d+.110,(u,z,d)

    def ray(u,z,tag,d):
        pt,n,i,_=bvh.ray_cast(p.point(u,z,1),-p.N,1.05)
        assert i is not None and owners[i].get(p.MARK)==tag,(u,z,tag,owners[i].name if i is not None else None)
        actual=(pt-p.point(u,z)).dot(p.N)
        assert abs(actual-d)<.0015,(u,z,tag,actual,d)
        probes[tag]+=1
    # Wall is intentionally window-free outside the existing doorway and the corner return.
    for u in (.53,1.56,2.48,3.06,3.88,5.37,6.25,8.0,11.3,13.1,15.6,17.4,19.45,22.23,24.65,26.36,28.21):
        for z in (3.48,4.53,5.79,6.71,7.84,8.97,9.89,10.67,11.62,12.71,13.68,14.62):
            if u<2.10 and z<3.806: continue
            ray(u,z,p.SKIN,p.DSKIN)
    for u in (2.44,5.53,7.29,11.37,15.91,18.77,22.48,25.52,28.51):
        for z in (.20,.86,1.27,1.82,2.81,3.11):
            ray(u,z,p.SKIN,p.DSKIN)
    for z in p.BELTS:
        for u in (.36,2.7,5.69,8.23,12.55,17.6,22.5,25.5,28.9):
            ray(u,z+.050,p.BELT,.246)
    for u in (.30,.70,1.31,1.71):
        for z in (.43,.98,1.42,1.91,2.41,2.85):
            ray(u,z,p.RETURN_GLASS,.111 if z<1.65 else .112)
        ray(u,3.174,p.RETURN_EAVE,.350)
    for u in (.012,1.066,1.995):
        ray(u,1.11,p.RETURN_RIB,.213 if u<.038 else .188)
    for u,z in ((3.197,1.85),(3.209,1.52)):
        ray(u,z,p.SIGN,.200)
    ray(p.AC_X-.062,p.AC_Z+.232,p.AC,.488)
    ray(p.AC_X+.271,p.AC_Z+.365,p.AC,.460)
    for z in (8.45,9.41,11.04,13.05,14.76):
        ray(p.RAIN_TUBE_X,z,p.PIPE,.279)
    for delta in (-.189,.041,.284):
        ray(p.UTILITY_X+delta,.353,p.PIPE,.252+.046*cos(pi/10))
    door=check_b066_north_door(scene)
    return {"editable_meshes":len(groups),"physical_geometry_probes":sum(probes.values()),
            "feature_probes":dict(probes),"hidden_but_unmodified_legacy_north_templates":len(originals),
            "preserved_live_doorway_tests":door}


def controls(scene):
    dg=bpy.context.evaluated_depsgraph_get()
    from refine_b066_south_facade import A as sw,N as ns
    zaxis=Vector((0,0,1))
    probes=[]
    w=-p.east.N
    for a,b,n in ((sw,p.B,w),(sw,p.east.A,ns),(p.east.A,p.east.B,p.east.N)):
        for f in (.061,.19,.38,.62,.84,.949):
            for z in (.54,2.11,4.23,7.53,10.37,13.43):
                at=a.lerp(b,f)+z*zaxis
                probes.append((at+1.55*n,-n,1.65))
    for u in (145,150,158,166,169):
        for v in (209,223,238,252,258):
            probes.append((Vector((u,v,21)),-zaxis,7.1))
    output=[]
    for at,direction,extent in probes:
        hit,pt,_,_,o,_=scene.ray_cast(dg,at,direction,distance=extent)
        output.append([o.name,[round(x,4) for x in pt]] if hit else None)
    return output


def snapshot(scene):
    return {"objects":{o.name:_fingerprint(o,False) for o in scene.objects if not o.get(p.MARK)},
            "scene_names":sorted(bpy.data.scenes.keys()),"protected_ray_locations":controls(scene)}


def main():
    a=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    scene=bpy.context.scene
    if a==["verify"]:
        print(json.dumps(check_b066_north_facade(scene),ensure_ascii=False,sort_keys=True),flush=True)
        return
    mode,out,baseline=a
    assert mode in ("apply","reopen")
    if mode=="apply":
        original=snapshot(scene)
        Path(baseline).write_text(json.dumps(original,ensure_ascii=False,sort_keys=True))
        print(json.dumps(p.apply_b066_north_facade(scene),ensure_ascii=False),flush=True)
    else:
        original=json.loads(Path(baseline).read_text())
    stats=check_b066_north_facade(scene)
    print("native features passed",flush=True)
    now=snapshot(scene)
    for k,v in original.items():
        if k=="objects":
            assert v==now[k],[(n,v.get(n),now[k].get(n)) for n in sorted(set(v)|set(now[k]))
                              if v.get(n)!=now[k].get(n)][:12]
        elif k=="protected_ray_locations":
            assert v==now[k],[(i,a,b) for i,(a,b) in enumerate(zip(v,now[k])) if a!=b][:12]
        else:
            assert v==now[k],(k,v,now[k])
    east=check_b066_east_facade(scene)
    stats.update({"mode":mode,"original_objects_unchanged":len(original["objects"]),
                  "original_scenes":len(original["scene_names"]),
                  "protected_ray_count":len(original["protected_ray_locations"]),
                  "verified_east_geometry_probes":east["physical_geometry_probes"]})
    print(json.dumps(stats,ensure_ascii=False,sort_keys=True),flush=True)
    if mode=="apply":
        bpy.ops.wm.save_as_mainfile(filepath=out,compress=True)


if __name__=="__main__":
    main()
