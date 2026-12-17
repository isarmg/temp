"""Actual reopened and reversible QA for the B025 southeastern stage."""
from pathlib import Path
from collections import Counter
import gzip
import json
import sys

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_teach11_southeast import (
    CUT_STYLE, CUTTER, GRADE, HIGH, LANDING, LEFT, LEGACY, OFF, OLD_MASK, OPEN,
    PORT, RISE, SCOPE, STAIRS_FRONT, TAG, TEXT, TREAD, WINDOWS, WINDOW_Z,
    frame, masked_existing, root_of,
)


def trace(scene,objects):
    dp=scene.view_layers[0].depsgraph
    v,fs,ns=[],[],[]
    for o in objects:
        if o.hide_render or o.hide_viewport or o.type!="MESH":
            continue
        e=o.evaluated_get(dp)
        m=e.to_mesh()
        try:
            i=len(v)
            v.extend(e.matrix_world@p.co for p in m.vertices)
            fs.extend(tuple(i+j for j in p.vertices) for p in m.polygons)
            ns.extend([o.name]*len(m.polygons))
        finally:e.to_mesh_clear()
    tree=BVHTree.FromPolygons(v,fs,epsilon=0)
    def cast(a,b):
        d=b-a
        p,_,i,_=tree.ray_cast(a,d.normalized(),d.length)
        return ((ns[i],p) if p is not None else ("",None))
    return cast


def controls(f,faces):
    for p in faces:
        if p is f:
            for i in range(36):
                x=(i+.5)*p.w/36
                for j in range(26):
                    z=.21+j*.733
                    if (x<10.55 or z>HIGH+.022 or (x>16.245 and x<LEFT-.035)) and z<19.59:
                        yield ("east_keep",p.p(x,1.99,z),p.p(x,-.38,z))
        else:
            for i in range(16):
                u=1.082+(p.w-2.164)*(i+.5)/16 if p.w>3 else p.w*(i+.5)/16
                for j in range(14):
                    z=.449+j*1.31
                    yield ("other_face",p.p(u,.929,z),p.p(u,-.39,z))
    for u in (24.26,28.8,32.58):
        yield ("original_roof",f.p(u,-.878,20.21),f.p(u,-.878,18.81))


def signature(o):
    n,p=o
    return (n, *(round(x,4) for x in p)) if p is not None else (n,)


from check_testing_east import check_testing_east


def check_generic_mask_layers(scene, view, building, generic, prior_ids):
    """Keep the old 326-face snapshot, and independently prove the upper edit."""
    from refine_test11_east_upper import COL as UPPER, MASK as TOP_MASK, frame as top_frame, legacy_scope
    top=generic.modifiers.get(TOP_MASK)
    upper=bpy.data.collections.get(UPPER)
    assert len(generic.data.polygons)==338
    if not top:
        assert upper is None, "Upper B025 façade exists without its companion mask"
        assert len(generic.evaluated_get(view.depsgraph).data.polygons)==326
        return

    assert upper is not None and upper.objects and all(o.parent==building for o in upper.objects)
    target,selected=legacy_scope(top_frame(scene))
    assert target==generic and not (selected & set(prior_ids))
    assert (top.type=='MASK' and top.invert_vertex_group and top.show_viewport and top.show_render
            and top.vertex_group==TOP_MASK and top.mode=='VERTEX_GROUP')
    index=generic.vertex_groups[TOP_MASK].index
    marked={p.index for p in generic.data.vertices
            if any(g.group==index and abs(g.weight-1.0)<1.e-6 for g in p.groups)}
    assert marked==selected

    def faces(mesh,omit=frozenset()):
        v=[tuple(round(k,6) for k in p.co) for p in mesh.vertices]
        return Counter((tuple(sorted(v[i] for i in poly.vertices)),poly.material_index,poly.use_smooth)
                       for poly in mesh.polygons if not omit.intersection(poly.vertices))

    both=faces(generic.evaluated_get(view.depsgraph).data)
    prior=set(prior_ids)
    assert both==faces(generic.data,prior|selected), "A non-target B025 window face changed"
    try:
        top.show_viewport=False
        view.update()
        before=generic.evaluated_get(view.depsgraph).data
        assert len(before.polygons)==326 and faces(before)==faces(generic.data,prior)
        assert sum(both.values())==len(before.polygons)-4
    finally:
        top.show_viewport=True
        view.update()
    assert faces(generic.evaluated_get(view.depsgraph).data)==both


def check_teach11_southeast(scene,layers,legacy_layers):
    r=root_of(scene)
    f,faces=frame(layers)
    c=bpy.data.collections[SCOPE]
    v=scene.view_layers[0]
    v.update()
    dp=v.depsgraph
    w=c.objects[TAG+"已证实东墙浅米底面"]
    blade=c.objects[CUTTER]
    assert blade.hide_get(view_layer=v) and blade.hide_render
    assert all(o.parent==r and not o.library and not o.data.library for o in c.objects)
    assert {o.data.body for o in c.objects if o.type=="FONT"}==set(TEXT)
    assert sum(o.type=="FONT" for o in c.objects)==3
    fonts=[]
    for o in c.objects:
        if o.type!="FONT":continue
        assert o.data.font.packed_file and o.get("字据")
        assert (o.rotation_euler.to_matrix()@Vector((0,0,1))).dot(f.n)>.99999
        e=o.evaluated_get(dp)
        m=e.to_mesh()
        try:
            assert len(m.polygons)>16, (o.name,len(m.polygons))
            assert 0.12<o.dimensions.x+o.dimensions.y<3.1,(o.name,o.dimensions)
        finally:e.to_mesh_clear()
        fonts.append(o.data.body)
    legacy,generic,ids=masked_existing(r,f)
    assert all(len(o.evaluated_get(dp).data.polygons)==0 for o in legacy)
    gmask=generic.modifiers[OLD_MASK]
    assert gmask.type=="MASK" and gmask.invert_vertex_group
    vg=generic.vertex_groups[gmask.vertex_group].index
    assert {x.index for x in generic.data.vertices if any(z.group==vg for z in x.groups)}==set(ids)
    check_generic_mask_layers(scene,v,r,generic,ids)
    dp=v.depsgraph
    mods=[r.modifiers[CUT_STYLE],w.modifiers[CUT_STYLE],gmask,*[o.modifiers[OFF] for o in legacy]]
    assert all(m.show_viewport and m.show_render for m in mods)
    for o in (r,w):
        m=o.modifiers[CUT_STYLE]
        assert m.type=="BOOLEAN" and m.object==blade and m.operation=="DIFFERENCE" and m.solver=="EXACT"

    shell=trace(scene,[r,w])
    glass=trace(scene,[c.objects[TAG+"冷灰青浅退实验窗"]])
    bars=trace(scene,[c.objects[TAG+"浅灰实见菱目护网"]])
    sills=trace(scene,[c.objects[TAG+"窄厚窗台"]])
    depth=rail_mesh=seats=0
    for x in WINDOWS:
        for z0,z1 in WINDOW_Z:
            for u,z in ((x+.291,z0+.46),(x-.351,z0+.825),(x+.419,z1-.301)):
                tag,p=shell(f.p(u,.294,z),f.p(u,-.307,z))
                assert not tag,(u,z,tag,p)
                tag,p=shell(f.p(u,-.309,z),f.p(u,-.43,z))
                assert tag==r.name and abs(f.local(p)[1]+.329)<.00012,(u,z,tag,p)
                tag,p=glass(f.p(u,.150,z),f.p(u,-.292,z))
                assert tag and abs(f.local(p)[1]+.182)<.00010
                depth+=1
            # Find real front-steel/rays rather than verifying only an input count.
            for sz in (.285,.523,.711):
                hits=[]
                for d in range(50):
                    u=x-.42+d*.016
                    n,p=bars(f.p(u,.171,z0+sz),f.p(u,.02,z0+sz))
                    if n:hits.append(p)
                assert 2<=len(hits)<35,(x,z0,sz,len(hits))
                assert all(.093<f.local(p)[1]<.106 for p in hits)
                rail_mesh+=len(hits)
            tag,p=sills(f.p(x,-.52,z0-.043),f.p(x,.239,z0-.043))
            assert tag and abs(f.local(p)[1]+.289)<.0001
            assert shell(f.p(x,.34,z0-.043),f.p(x,-.043,z0-.043))[0]
            seats+=1

    stairs=trace(scene,[c.objects[TAG+"三级浅灰踩面"],c.objects[TAG+"实心接地门前平台"]])
    stair_probes=0
    for x in (PORT[0]+.41,sum(PORT)/2,PORT[1]-.42):
        for i in range(3):
            d=STAIRS_FRONT-(i+.5)*TREAD
            n,p=stairs(f.p(x,d,1.),f.p(x,d,GRADE-.04))
            assert n==TAG+"三级浅灰踩面" and abs(p.z-(GRADE+(i+1)*RISE))<.00007,(n,p)
            stair_probes+=1
        n,p=stairs(f.p(x,1.16,.995),f.p(x,1.16,GRADE-.04))
        assert n==TAG+"实心接地门前平台" and abs(p.z-LANDING)<.00007
    body=trace(scene,[r])
    door=0
    for x in (OPEN[0]+.374,sum(OPEN)/2,OPEN[1]-.388):
        for z in (LANDING+.33,1.49,2.51):
            n,p=body(f.p(x,1.225,z),f.p(x,-.762,z))
            assert not n,(x,z,n,p)
            n,p=body(f.p(x,-.765,z),f.p(x,-.847,z))
            assert n==r.name and abs(f.local(p)[1]+.809)<.0001,(x,z,n,p)
            door+=1

    all_=set(r.children)|{r}
    after=trace(scene,all_)
    try:
        for o in c.objects:
            if o is not blade:o.hide_render=True
        for m in mods:m.show_viewport=False
        v.update()
        assert all(len(o.evaluated_get(v.depsgraph).data.polygons)==len(o.data.polygons) for o in legacy)
        before=trace(scene,all_)
        temporarily_hidden = [o for o in c.objects if not o.hide_get(view_layer=v)]
        try:
            for o in temporarily_hidden:
                o.hide_set(True, view_layer=v)
            v.update()
            legacy_readback = check_testing_east(scene,legacy_layers)
        finally:
            for o in temporarily_hidden:
                o.hide_set(False, view_layer=v)
            v.update()
        ct=Counter()
        for kind,a,b in controls(f,faces):
            na,pa=before(a,b); nb,pb=after(a,b)
            assert na==nb and ((pa is None and pb is None) or (pa is not None and pb is not None and (pa-pb).length < .00020)), (kind,f.local(a),na,pa,nb,pb)
            ct[kind]+=1
        for z in (.76,1.87,3.77,5.49):
            a,b=f.p(13.81,1.67,z),f.p(13.81,-.034,z)
            assert before(a,b)[0] in {o.name for o in legacy},(z,before(a,b))
            assert after(a,b)[0] and after(a,b)[0] not in {o.name for o in legacy},(z,after(a,b))
    finally:
        for o in c.objects:
            if o is not blade:o.hide_render=False
        for m in mods:m.show_viewport=True
        v.update()
    return {"editable_meshes":sum(o.type=="MESH" for o in c.objects)-1,"editable_signs":len(fonts),
            "photographic_bays":len(WINDOWS),"rows":len(WINDOW_Z),"closed_window_reveal_rays":depth,
            "screen_stem_hits":rail_mesh,"sill_to_wall":seats,"operable_masked_old_entry_pieces":len(legacy),
            "operable_masked_old_window_faces":len(ids)//4,"original_opening_does_not_survive":4,
            "stair_treads_checked":stair_probes,"door_opaque_after_recess":door,
            "untouched_rays":sum(ct.values()),"untouched_groups":dict(ct),
            "legacy_readback_when_restored":legacy_readback}


def layers_path(path):
    with gzip.open(path,"rt") as h:return json.load(h)


if __name__=="__main__":
    s=bpy.context.scene
    full_path, scope_path = sys.argv[sys.argv.index("--")+1:]
    print("TEACH11_SOUTHEAST_REOPEN", json.dumps(check_teach11_southeast(
        s, layers_path(full_path), layers_path(scope_path)), ensure_ascii=False))
