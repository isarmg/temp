"""The narrowed i6 correction removes actual ghost surfaces, not the real dark bay."""
from __future__ import annotations
from collections import Counter
import bpy
from check_dorm19_south_entry import eq,trace
from refine_dorm19_south_entry import frame as mainframe
from refine_dorm19_south_east_return import Return
from refine_dorm19_east_inner_ledge_correction import (
    BLADE,CATEGORIES,D,MOD,SCOPE,TARGET,X,Z,frame,root_of,targets,
)


def _tests(r,f):
    for x in (.198,.404,.622,.829,.947,1.129,1.276,1.489,1.656,1.907,2.307,4.509,8.127,12.830,16.207,18.844):
        for z in (.183,1.221,2.491,3.851,4.558,5.645,7.771,9.794,11.634,12.003):
            yield "i6_unchanged_lower",f.p(x,.984,z),f.p(x,-.108,z)
    for x in (.207,.407,.594,1.851,2.226,3.194,4.818,7.853,9.818,13.219,
              15.571,15.963,16.175,17.331,18.227,19.013):
        for z in (13.761,14.982,17.421,20.66,24.78,29.04,33.552,37.867,40.514,43.784,44.572):
            yield "i6_real_upper_and_outer_end",f.p(x,.954,z),f.p(x,-.163,z)
    x=mainframe(r)
    for u in (-16.445,-9.211,-5.866,-1.71,2.062,7.707,13.222,15.772,16.819,17.701,18.213):
        for z in (.261,1.133,2.43,3.72,4.31,5.211,7.612,9.856,13.474,18.72,24.693,32.27,39.748,43.782):
            yield "i7_verified_corner_and_entrance",x.p(u,1.017,z),x.p(u,-1.617,z)
    ps=[r.matrix_world@p.co for p in r.data.vertices[:12]]
    w=Return(ps[2],ps[3])
    for a in (.443,1.871,3.218,5.714,8.223,10.672,13.798,15.139,18.238):
        for z in (.205,1.27,3.409,5.226,7.819,11.577,13.554,17.654,23.34,31.941,41.557):
            yield "i8_previous_west_upper_and_outer",w.p(a,.929,z),w.p(a,-.417,z)
    for u in (-24.29,-9.648,0.,8.686,19.333,24.01):
        for d in (-.117,-1.86,-4.44,-7.16,-13.741):
            yield "roof_unchanged",x.p(u,d,47.588),x.p(u,d,32.91)


def check_dorm19_east_inner_ledge_correction(scene,layers=None):
    v=scene.view_layers[0];v.update()
    r=root_of(scene);f=frame(r);c=bpy.data.collections[SCOPE]
    cut=c.objects[BLADE]
    assert len(c.objects)==1 and cut.type=="MESH" and len(cut.data.vertices)==8 and cut.parent==r
    assert cut.hide_render and cut.hide_get(view_layer=v) and not(cut.library or cut.data.library)
    selected=targets(scene,r);mods=[o.modifiers[MOD] for o in selected]
    assert all(m.type=="BOOLEAN" and m.operation=="DIFFERENCE" and m.solver=="EXACT" and m.object==cut
               and m.show_viewport and m.show_render for m in mods)
    included={r,*r.children}
    actual=trace(scene,included);remaining=trace(scene,selected)
    limited_ribbon=trace(scene,[selected[-1]])
    finished=[]
    safeguards=[(k,a,b,actual(a,b)) for k,a,b in _tests(r,f)]
    for z0 in (12.420,15.230,18.040,20.850,23.660,26.470,29.280,32.090,34.900,37.710,40.520):
        for x in (.891,1.110,1.348,1.606,1.687):
            a,b=f.p(x,.944,z0),f.p(x,-.037,z0)
            n,p=remaining(a,b)
            assert not n,(x,z0,n,p)
            n,p=actual(a,b)
            assert n and f.local(p)[1]<.395,(x,z0,n,p)
            finished.append((x,z0,a,b))
    # The old rail pieces sit fully outboard of the actual trim land;
    # use both heights of the old horizontal rods at identical profiles.
    rails=[]
    for z0 in (12.420,15.230,18.040,20.850,23.660,26.470,29.280,32.090,34.900,37.710,40.520):
        for dh in (.102,1.001):
            for x in (.875,1.098,1.307,1.559):
                a,b=f.p(x,.943,z0+dh),f.p(x,.627,z0+dh)
                assert not remaining(a,b)[0],(x,z0,dh)
                rails.append((a,b))
    strips=[]
    for zs in (15.154,20.774,26.394,32.014,37.634):
        for x in (.211,.646,1.351):
            a,b=f.p(x,.338,zs),f.p(x,-.016,zs)
            assert not limited_ribbon(a,b)[0],(x,zs,limited_ribbon(a,b))
            strips.append((a,b))
    old=Counter();stable=Counter()
    try:
        for m in mods:m.show_viewport=False;m.show_render=False
        v.update();before=trace(scene,included);old_shelves=trace(scene,selected)
        for x,z,a,b in finished:
            n,p=old_shelves(a,b)
            assert n.startswith(CATEGORIES[0]) and abs(f.local(p)[1]-.825)<.00018,(x,z,n,p)
            old["detached_shelf_faces_restored"]+=1
        for a,b in rails:
            n,p=old_shelves(a,b)
            assert n.startswith((CATEGORIES[1],CATEGORIES[2])) and f.local(p)[1]>.719,(f.local(a),n,p)
            old["detached_rail_faces_restored"]+=1
        ribbon=trace(scene,[selected[-1]])
        for a,b in strips:
            n,p=ribbon(a,b)
            assert n.startswith(CATEGORIES[-1]) and abs(f.local(p)[1]-.2025)<.0002,(f.local(a),n,p)
            old["shadow_ribbon_stub_restored"]+=1
        for k,a,b,hit in safeguards:
            was=before(a,b)
            assert eq(hit,was),(k,f.local(a),was,hit)
            stable[k]+=1
    finally:
        for m in mods:m.show_viewport=True;m.show_render=True
        v.update()
    return dict(white_ghost_projection_rows=11,actual_removed_white_face_hits=len(finished),
                actual_removed_rail_hits=len(rails),remaining_ribbon_rows_trimmed=5,obsolete_ribbon_surface_hits=len(strips),
                only_four_legacy_meshes_affected=len(mods),
                reversible_source_hits=dict(old),retained_physical_controls=dict(stable))

