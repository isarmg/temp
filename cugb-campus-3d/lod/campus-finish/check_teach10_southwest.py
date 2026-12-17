"""Teach10 southwestern addition: current release, independent readback, and original west QA."""
import gzip, hashlib, json, sys
from array import array
from pathlib import Path
from collections import Counter
import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_teach10_southwest import BANDS,COL,END,PREFIX,WINDOWS,UNITS,SouthFace,apply_teach10_southwest

def fingerprint(scene):
    result={}; cache={}
    for o in scene.objects:
        a=(o.name,tuple(round(float(q),7)for m in o.matrix_world for q in m),
           o.hide_render,o.hide_viewport,o.hide_get(),o.data.name if o.data else None,
           [c.name for c in o.users_collection],o.parent.name if o.parent else None,
           [(m.name,m.type)for m in o.modifiers],
           [m.material.name if m.material else "" for m in o.material_slots], o.get("档案编号",""))
        v=b""
        if o.type=="MESH":
            k=o.data.as_pointer()
            if k not in cache:
                h=hashlib.sha256()
                for rows,prop,typ,num in ((o.data.vertices,"co","f",3),
                                      (o.data.loops,"vertex_index","i",1),
                                      (o.data.polygons,"loop_total","i",1),
                                      (o.data.polygons,"material_index","i",1)):
                    b=array(typ,[0])*(len(rows)*num);rows.foreach_get(prop,b)
                    h.update(len(rows).to_bytes(8,"little"));h.update(b.tobytes())
                cache[k]=h.digest()
            v=cache[k]
        result[o.name]=hashlib.sha256(repr(a).encode()+v).hexdigest()
    return result

def assembly(f,skip=()):
    P=[];F=[];labels=[]
    for o in (f.root,*f.root.children):
        if o.type!="MESH" or o.hide_render or o.hide_viewport or o.name in skip:continue
        k=len(P);P.extend(o.matrix_world@v.co for v in o.data.vertices)
        for p in o.data.polygons:
            F.append([k+i for i in p.vertices]); labels.append(o.name)
    return BVHTree.FromPolygons(P,F),labels

def probe(f,d,u,z):
    bvh,labels=d
    p,n,i,_=bvh.ray_cast(f.p(u,.665,z),-f.n,.73)
    assert p is not None,(u,z)
    return labels[i],round(f.local(p)[1],6),n.dot(f.n)

def verify(scene):
    f=SouthFace(scene)
    g=bpy.data.collections[COL]; part=list(g.objects); names={o.name for o in part}
    assert len(part)==20 and apply_teach10_southwest(scene)==g
    assert len(g.all_objects)==20 and all(scene.objects.get(o.name)==o for o in part)
    legacy=bpy.data.collections["B033 · 教10楼 · 西门实景"]
    assert names.isdisjoint({o.name for o in legacy.all_objects})
    assert all(o.parent==f.root and o.type=="MESH" and o.visible_get() and not o.hide_render
        and o.name.startswith(PREFIX) and len(o.data.materials)==1 for o in part)
    for o in part:
        bm=bmesh.new()
        try:
            bm.from_mesh(o.data)
            assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0,o.name
        finally:bm.free()
        for v in o.data.vertices:
            u,d,z=f.local(o.matrix_world@v.co)
            assert -.03<u<END+.038 and -.031<d<.564 and -.031<z<15.226,(o.name,u,d,z)
    q=assembly(f);orig=assembly(f,names)
    stat=Counter()
    for i,(a,b,bays) in enumerate(WINDOWS):
        for j,(c,d) in enumerate(bays):
            for v in (a+.265,a+.77,b-.235):
                faces=[]
                for fraction in (.22,.28,.35,.65,.73,.81):
                    n,y,nz=probe(f,q,c+(d-c)*fraction,v)
                    if n.endswith("玻璃"):
                        assert abs(y-.129)<.000024 and nz>.999,(n,y,nz)
                        faces.append(n)
                assert len(faces)>=4,(i,j,v,faces)
                stat["confirmed_window_rays"]+=len(faces)
    for z in BANDS:
        for u in (1.,2.24,4.11,5.57,7.02,8.8,10.73,11.99):
            n,y,nz=probe(f,q,u,z)
            assert n.startswith(PREFIX) and ("横带" in n or "竖肋" in n) and nz>.999,(n,y,nz)
            stat["frame_tie_rays"]+=1
    for u,z in UNITS:
        n,y,nz=probe(f,q,u,z+.019)
        assert n==PREFIX+"外机暗圆风扇腔" and abs(y-.548)<.000025 and nz>.999,(n,y,nz)
        stat["visible_units"]+=1
    for u in (2.95,6.65,10.30,11.77):
        for z in (2.1,4.42,7.01,10.69,12.6,13.71):
            n,y,nz=probe(f,q,u,z)
            assert n.startswith(PREFIX) and ("砖实墙" in n or "竖肋" in n),(n,y,nz)
            stat["unconfirmed_no_aperture"]+=1
    for u in (13.2,16.6,20.85,24.85,29.5,34.9):
        for z in (.61,2.3,5.6,9.4,12.8):
            assert probe(f,q,u,z)==probe(f,orig,u,z)
            stat["east_remainder_unchanged"]+=1
    dg=bpy.context.evaluated_depsgraph_get()
    for u in (.44,2.19,5.56,8.62,11.79):
        ok,p,_,_,o,_=scene.ray_cast(dg,f.p(u,.28,.57),Vector((0,0,-1)),distance=.81)
        assert ok and -.11<p.z<.215 and not o.name.startswith(PREFIX),(u,p,o)
        stat["existing_ground_clearance"]+=1
    return dict(stat)

def old_west(scene,repo):
    from check_teach10 import check_teach10
    with gzip.open(repo/"lod/conference-east/scope-layers.json.gz","rt") as f:
        layers=json.load(f)
    result=check_teach10(scene,layers)
    assert result["editable_signs"]==2 and result["visible_glass_rays"]==7
    return result

def main():
    mode,*arg=sys.argv[sys.argv.index("--")+1:]
    s=bpy.context.scene;bpy.context.view_layer.update()
    if mode=="verify":
        repo,=map(Path,arg)
        print("B033 SOUTHWEST RELEASE PASS",verify(s),"ORIGINAL WEST",old_west(s,repo),flush=True)
        return
    target,memo,repo=map(Path,arg)
    assert mode in {"apply","reopen"}
    if mode=="apply":
        assert bpy.data.collections.get(COL) is None and not target.exists()
        assert Path(bpy.data.filepath).resolve()!=target.resolve()
        before=fingerprint(s); old=old_west(s,repo)
        memo.write_text(json.dumps({"objects":before,"west":old},ensure_ascii=False))
        apply_teach10_southwest(s)
        after=fingerprint(s)
        assert all(after.get(k)==v for k,v in before.items())
        assert old_west(s,repo)==old
        print("B033 APPLIED",len(before),verify(s),flush=True)
        bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
    else:
        assert Path(bpy.data.filepath).resolve()==target.resolve()
        expected=json.loads(memo.read_text());after=fingerprint(s)
        assert all(after.get(k)==v for k,v in expected["objects"].items())
        assert set(after)-set(expected["objects"])=={o.name for o in bpy.data.collections[COL].objects}
        old=old_west(s,repo)
        assert old==expected["west"]
        print("B033 REOPEN PASS",len(expected["objects"]),len(after),verify(s),"ORIGINAL WEST",old,flush=True)

if __name__=="__main__":main()
