"""Check real facade cuts, preserve other faces, and verify native .blend round-trip."""
from collections import Counter
import json
from pathlib import Path
import sys

import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0,str(Path(__file__).resolve().parent))

import refine_b066_east_facade as patch
import refine_b066_south_facade as south
from check_b066_south_facade import _fingerprint, check_b066_south_facade


def check_b066_east_facade(scene):
    root,old=patch.target(scene)
    col=bpy.data.collections[patch.SCOPE]
    entries={o.get(patch.MARK):o for o in col.objects}
    assert set(entries)==patch.VISIBLE and len(entries)==len(col.objects)
    for o in entries.values():
        assert o.type=="MESH" and o.parent==root and not o.modifiers and o.library is None
        assert not o.hide_render and not o.hide_get()
        bm=bmesh.new()
        try:
            bm.from_mesh(o.data)
            assert all(e.is_manifold and e.is_contiguous for e in bm.edges),o.name
            assert bm.calc_volume(signed=True) > .00001,o.name
        finally:
            bm.free()
    dg=bpy.context.evaluated_depsgraph_get()
    counts=Counter()
    # Cache the actual, reloaded mesh topology for the dense facade-only probes.
    # Full exterior-scene rays below independently check visibility and unchanged neighbors.
    verts,faces,owners=[],[],[]
    for o in entries.values():
        evaluated=o.evaluated_get(dg)
        mesh=evaluated.to_mesh()
        try:
            k=len(verts)
            verts.extend(evaluated.matrix_world@v.co for v in mesh.vertices)
            faces.extend(tuple(k+i for i in f.vertices) for f in mesh.polygons)
            owners.extend([o]*len(mesh.polygons))
        finally:
            evaluated.to_mesh_clear()
    bvh=BVHTree.FromPolygons(verts,faces)

    def first(u,z,d=1.65,distance=1.7):
        q,n,i,_=bvh.ray_cast(patch.point(u,z,d),-patch.N,distance)
        return i is not None,q,n,i,owners[i] if i is not None else None,None

    def ray(u,z,key,depth=None,d=1.65,distance=1.7):
        h,q,_,_,o,_=first(u,z,d,distance)
        assert h and o and o.get(patch.MARK)==key,(u,z,key,o.name if o else None)
        if depth is not None:
            measured=(q-patch.point(u,z)).dot(patch.N)
            assert abs(measured-depth)<.0015,(u,z,key,measured,depth)
        counts[key]+=1

    low,vent,high=patch.ROWS
    for u,w in patch.BAYS:
        for tag,(z0,z1) in ((patch.MID_GLASS,low),(patch.TOP_GLASS,high)):
            for dx in (-.36,-.15,.15,.36):
                for f in (.28,.68):
                    ray(u+w*dx,z0+(z1-z0)*f,tag,.074)
            ray(u,z0+(z1-z0)*.46,patch.FRAMES,.123)
        z0,z1=vent
        p=(z1-z0-.054)/7
        for i in range(7):
            z=z0+.028+p*i
            for dx in (-.291,.291):
                ray(u+w*dx,z+.25*p,patch.VENT,.168)
                ray(u+w*dx,z+.71*p,patch.VENT_DARK,.064)
    for u,w,grille in patch.GROUND:
        z0,z1=patch.GROUND_Z
        hits=Counter()
        quadrants=set()
        if grille:
            # Avoid aliasing the 138 mm diamond repeat with a sparse Cartesian grid.
            xs=tuple(-.420+.840*(i+.37)/17 for i in range(17))
            xs=tuple(dx for dx in xs if abs(dx*w)>.060)
            zs=tuple(1.12+1.85*(i+.42)/23 for i in range(23))
            zs=tuple(z for z in zs if abs(z-(z0+(z1-z0)*.49))>.071)
        else:
            xs=(-.385,-.255,-.143,.144,.257,.388)
            zs=(1.26,1.67,2.52,2.92)
        for dx in xs:
            for z in zs:
                h,q,_,_,o,_=first(u+dx*w,z)
                assert h and o,(u,dx,z)
                tag,depth=o.get(patch.MARK),(q-patch.point(u+dx*w,z)).dot(patch.N)
                if grille and tag==patch.SCREEN:
                    assert .141 < depth < .171,(u,z,depth)
                else:
                    assert tag==patch.GROUND_GLASS and abs(depth-.074)<.0015,(u,dx,z,tag,depth)
                    quadrants.add((dx<0,z<z0+(z1-z0)*.49))
                hits[tag]+=1
                counts[tag]+=1
        assert len(quadrants)==4,(u,quadrants)
        if grille:
            assert .62<hits[patch.GROUND_GLASS]/sum(hits.values())<.90,(u,hits)
        else:
            assert hits[patch.GROUND_GLASS]==24,(u,hits)
            ray(u,1.58,patch.FRAMES,.123)
            ray(u+.20,.91+(3.14-.91)*.49,patch.FRAMES,.123)
    for i,(u,w,h) in enumerate(patch.DOORS):
        for dx in (-.35,-.20,.20,.35):
            for f in (.29,.56,.81):
                z=h*f
                ray(u+dx*w,z,patch.DOOR,.113)
        for dx in (-.47,.47):
            ray(u+dx*w,h*.72,patch.DOOR_METAL,.143)
        sill=patch.DOOR_SILLS[i]
        front=patch.SILL_FRONTS[i]
        for d in (.16,.225,front-.012):
            ok,pt,_,_,o,_=scene.ray_cast(dg,patch.point(u,.52,d),Vector((0,0,-1)),distance=.55)
            assert ok and o.get(patch.MARK)==patch.SILLS,(i,d,o.name if o else None)
            f=(d-patch.SILL_BACK_D)/(front-patch.SILL_BACK_D)
            measured=(sill+.006)*(1-f)+patch.SILL_NOSE_Z*f
            assert abs(pt.z-measured)<.0015,(i,d,pt.z,measured)
        ok,pt,_,_,o,_=scene.ray_cast(dg,patch.point(u,.52,front+.021),Vector((0,0,-1)),distance=.55)
        assert ok and o!=entries[patch.SILLS] and 0 < patch.SILL_NOSE_Z-pt.z < .020,(i,pt.z,o.name if o else None)
        counts[patch.SILLS]+=4
    for u,w,z,d in patch.CANOPIES:
        for dx in (-.39,-.16,.16,.39):
            ray(u+w*dx,z+.052,patch.CANOPY,d)
    u,w,z0,z1=patch.TALL_VENT
    p=(z1-z0-.054)/18
    for i in range(18):
        z=z0+.028+i*p
        for dx in (-.30,.30):
            ray(u+w*dx,z+.25*p,patch.VENT,.168)
            ray(u+w*dx,z+.71*p,patch.VENT_DARK,.064)
    for j,(u,w) in enumerate(patch.UNITS):
        z=10.93+(.00,.035,-.04,.04,.006,-.021)[j]
        ray(u-.062,z+.244,patch.A_C_FAN,.527)
        ray(u+w*.43,z+.367,patch.A_C,.483)
    for u,h,r in patch.PIPES:
        for z in (.90,min(7,h-.6)):
            ray(u,z,patch.PIPE,.201+2*r)
    for u in (.61,8.0,15.0,22.2,27.8,33.4,36.6,50.0,55.1):
        for z in patch.BELTS:
            ray(u,z+.057,patch.BELT,.254)
    for u in (.60,1.50,8.21,15.11,22.87,27.91,33.69,36.68,50.16,55.53):
        for z in (4.38,6.66,8.30,9.01,10.58,13.92):
            ray(u,z,patch.SKIN,patch.TILE_D)
    for u in (26.50,49.0,50.16,52.44,55.53):
        for z in (.69,1.23,1.91,2.67):
            ray(u,z,patch.SKIN,patch.TILE_D)

    oldplanes=patch.template_faces(old,dg)
    assert len(oldplanes)==col["保留的旧东示意平面"]
    for u,z,d in oldplanes:
        # Starting close to the facade avoids any unrelated foreground hardware.
        h,q,_,_,o,_=scene.ray_cast(dg,patch.point(u,z,1.47),-patch.N,distance=1.49)
        assert h and o.get(patch.MARK) in patch.VISIBLE,(u,z,o.name if o else None)
        assert (q-patch.point(u,z)).dot(patch.N)>d+.012,(u,z,d)
    for u,z,d,key,expect in ((-.71,4.5,.10,patch.EDGE,-.141),(-.71,6.41,.10,patch.BELT,-.251),
                             (patch.L+.71,5.8,.10,patch.EDGE,patch.L+.009)):
        direction=patch.T if expect<0 else -patch.T
        h,q,_,_,o,_=scene.ray_cast(dg,patch.point(u,z,d),direction,distance=.9)
        assert h and o.get(patch.MARK)==key,(u,z,key,o.name if o else None)
        assert abs((q-patch.A).dot(patch.T)-expect)<.0015,(u,z,q)
    return {"editable_meshes":len(entries),"physical_geometry_probes":sum(counts.values()),
            "feature_probes":dict(counts),"legacy_east_planes_covered_not_mutated":len(oldplanes),"corner_join_probes":3,
            "shared_rows":len(patch.BAYS),"ground_windows":len(patch.GROUND),"service_doorways":len(patch.DOORS)}


def controls(scene):
    dg=bpy.context.evaluated_depsgraph_get()
    nw=Vector((141.953,260.583,0));sw=south.A
    ns=(patch.B-nw).normalized()
    north=Vector((-ns.y,ns.x,0))
    west=-patch.N
    zaxis=Vector((0,0,1))
    rays=[]
    for a,b,n in ((sw,nw,west),(nw,patch.B,north),(sw,patch.A,south.N)):
        for f in (.055,.15,.30,.48,.61,.72,.86,.956):
            for z in (.38,1.45,2.50,4.69,6.93,10.34,14.01):
                rays.append((a.lerp(b,f)+z*zaxis+1.30*n,-n,1.35))
    for fx in (.07,.25,.42,.65,.88,.97):
        for fy in (.075,.245,.41,.595,.75,.903):
            p=sw.lerp(patch.A,fx).lerp(nw.lerp(patch.B,fx),fy)
            rays.append((p+21*zaxis,-zaxis,7.1))
    out=[]
    for origin,direction,distance in rays:
        hit,co,_,_,o,_=scene.ray_cast(dg,origin,direction,distance=distance)
        out.append([o.name,[round(f,4) for f in co]] if hit else None)
    return out


def snapshot(scene):
    return {"objects":{o.name:_fingerprint(o,False) for o in scene.objects if not o.get(patch.MARK)},
            "controls":controls(scene),"scenes":sorted(bpy.data.scenes.keys()),
            "inherited_south":check_b066_south_facade(scene)}


def main():
    args=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    scene=bpy.context.scene
    if args==["verify"]:
        print(json.dumps(check_b066_east_facade(scene),ensure_ascii=False,sort_keys=True))
        return
    assert len(args)==3,args
    mode,out,baseline=args
    if mode=="apply":
        original=snapshot(scene)
        Path(baseline).write_text(json.dumps(original,ensure_ascii=False,sort_keys=True))
        print(json.dumps(patch.apply_b066_east_facade(scene),ensure_ascii=False,sort_keys=True))
    else:
        assert mode=="reopen"
        original=json.loads(Path(baseline).read_text())
    stats=check_b066_east_facade(scene)
    now=snapshot(scene)
    for k,v in original.items():
        if k=="objects":
            assert v==now[k],[(name,v.get(name),now[k].get(name)) for name in sorted(set(v)|set(now[k]))
                              if v.get(name)!=now[k].get(name)][:8]
        elif k=="controls":
            assert v==now[k],[(i,a,b) for i,(a,b) in enumerate(zip(v,now[k])) if a!=b][:8]
        else:
            assert v==now[k],(k,v,now[k])
    stats.update({"mode":mode,"verified_previous_south_rays":now["inherited_south"]["new_rays"],
                  "original_objects_identical":len(original["objects"]),
                  "protected_north_west_south_roof_rays":len(original["controls"]),
                  "original_scenes":len(original["scenes"])})
    print(json.dumps(stats,ensure_ascii=False,sort_keys=True))
    if mode=="apply":
        bpy.ops.wm.save_as_mainfile(filepath=out,compress=True)


if __name__=="__main__":
    main()
