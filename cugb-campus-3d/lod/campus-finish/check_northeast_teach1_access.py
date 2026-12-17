"""Run against a saved/reopened candidate; with -- BASE also verify untouched meshes."""
import array
import hashlib
import math
import pathlib
import sys

import bpy
from mathutils import Vector

sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
import refine_northeast_teach1_access as p

def objects_fingerprint(scene,omit=()):
    """Coordinates/topology, material slots, transform, visibility and room membership."""
    result={}
    mesh_cache={}
    for o in scene.objects:
        if o.name in omit:
            continue
        digest=""
        if o.type=="MESH":
            me=o.data
            key=me.as_pointer()
            if key not in mesh_cache:
                h=hashlib.sha256()
                for collection,keyname,fmt,width in (
                    (me.vertices,"co","f",3), (me.edges,"vertices","i",2),
                    (me.loops,"vertex_index","i",1), (me.polygons,"loop_total","i",1),
                    (me.polygons,"material_index","i",1)):
                    v=array.array(fmt,[0])*(len(collection)*width)
                    collection.foreach_get(keyname,v)
                    h.update(len(collection).to_bytes(8,"little"))
                    h.update(v)
                h.update(repr(tuple(m.name if m is not None else None for m in me.materials)).encode())
                mesh_cache[key]=h.hexdigest()
            digest=mesh_cache[key]
        result[o.name]=(o.type,digest,tuple(round(v,6) for row in o.matrix_world for v in row),
                        o.hide_viewport,o.hide_render,
                        tuple(sorted(c.name for c in o.users_collection)),
                        tuple((m.name,m.type,m.show_viewport,m.show_render) for m in o.modifiers))
    return result

def verify(scene):
    c=bpy.data.collections.get(p.COL)
    if c is None:
        raise AssertionError("No candidate collection present")
    actual={o.name:o for o in c.objects}
    assert set(actual)=={p.ROAD,p.CURB,p.WALK,p.PAINT}
    ref=p.base_faces(scene.objects[p.BASE])
    a,b,curr,w,paint=[p.bvh(o) for o in (scene.objects[p.BASE],actual[p.ROAD],actual[p.CURB],actual[p.WALK],actual[p.PAINT])]
    ground=p.bvh(scene.objects["OSM 校园地表"])
    plinth=p.bvh(scene.objects[p.PLINTH]);drip=p.bvh(scene.objects[p.DRIP])
    dg=bpy.context.evaluated_depsgraph_get()
    test=0
    for i in range(110):
        y=p.Y0+(p.Y1-p.Y0)*(i+.65)/110
        west,e,foot,back,out,k=p.offsets(y,ref)
        hit,pnt,_,_,ob,_=scene.ray_cast(dg,((west+e)/2,y,.55),(0,0,-1),distance=.8)
        assert hit and ob.name==p.BASE and abs(pnt.z-p.Z0)<.0012,(y,str(ob))
        for x in (e-.021,e-.012):
            q=p.cast(a,x,y)
            r=p.cast(b,x,y)
            assert q and r and abs(q.z-r.z)<.0015,(x,y,str(q),str(r))
            test+=1
        for x in (e+.018,(e+foot)*.5,foot-.012):
            q=p.cast(b,x,y)
            assert q and abs(q.z-p.Z0)<.001,(x,y,q)
            test+=1
        r,n,_,_=curr.ray_cast(Vector((back-.012,y,.53)),Vector((0,0,-1)),1)
        assert r is not None and n.z>.70 and abs((r.z-p.Z0)-(.001+.122*k))<.0026,(y,str(r),str(n))
        for f in (.10,.38,.65,.90):
            x=back+(out-back)*f
            q,n,_,_=w.ray_cast(Vector((x,y,.55)),Vector((0,0,-1)),1)
            assert q and n.z>.94 and -.033<q.z<(p.Z0+.125),(x,y,q,n)
            if k>.999:
                assert p.Z0+.095<q.z<p.Z0+.125,(x,y,q)
            base=p.cast(ground,x,y)
            q0,_,_,_=w.ray_cast(Vector((x,y,-.50)),Vector((0,0,1)),1)
            assert q0 and base and q0.z<base.z<q.z,(y,x,q0,base,q)
            test+=1
        if 277.15<y<285.05:
            x=foot-.151
            q=p.cast(paint,x,y)
            assert q and abs(q.z-(p.Z0+.0032))<.0005,(x,y,q)
            test+=1
        test+=2
    # Independently locate the two existing physical surface seams.
    for y in (280.800,280.910,281.020):
        _,_,_,_,out,_=p.offsets(y,ref)
        for dx in (.029,.051):
            q0,q1=p.cast(w,out-dx,y),p.cast(drip,out-dx,y)
            assert q0 and q1 and abs(q0.z-q1.z)<.006,(out-dx,y,"no level seat at south drip edge",q0,q1)
    for i in range(24):
        y=282.0+(287.88-282.)*i/23
        _,_,_,_,out,_=p.offsets(y,ref)
        assert p.cast(w,out-.02,y),(out,y,"no approach paving by the plinth")
        assert p.cast(plinth,out-.02,y) and p.cast(plinth,out+.03,y),(out,y,"plinth seam is not physically adjoining")
    for name in (p.ROAD,p.WALK,p.CURB,p.PAINT):
        yy=[(actual[name].matrix_world@v.co).y for v in actual[name].data.vertices]
        assert min(yy)>=p.Y0-.001 and max(yy)<=p.Y1+.001
    for yn in (275.6,288.40,305.,326.,338.,344.):
        west,east=p.bounds(ref,yn)
        for x in (west+.12,(west+east)*.5,east-.12):
            assert p.cast(a,x,yn)
            for testob in (b,curr,w,paint):
                assert p.cast(testob,x,yn) is None
    print(f"Northeast teach-1 west approach: {test} physical probes, 30 building-seam plus 18 unchanged distance controls, 4 editable meshes")
    return tuple(actual)

scene=bpy.context.scene
changed = verify(scene)
arg=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
if arg:
    before=objects_fingerprint(scene,changed)
    bpy.ops.wm.open_mainfile(filepath=str(pathlib.Path(arg[0]).resolve()))
    original=objects_fingerprint(bpy.context.scene)
    if original!=before:
        delta=sorted(set(original)^set(before))
        delta.extend(k for k in (original.keys() & before.keys()) if original[k]!=before[k])
        raise AssertionError(("unexpected existing scene changes",delta[:20]))
    print(f"{len(original)} pre-existing objects unchanged, including all original road and building meshes")
