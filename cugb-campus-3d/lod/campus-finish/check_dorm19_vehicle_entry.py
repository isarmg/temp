"""Readback of separate mouths, their road connector, and non-regression at B012."""
from __future__ import annotations
import bpy
from mathutils import Vector
from check_dorm19_south_entry import eq, trace
from refine_dorm19_b1_side_stairs import grade_surfaces
from refine_dorm19_vehicle_entry import (
    BLADE, CUT, DEPTH, EXIT, FLOOR, GROUND, INBOUND, MASK, ROAD_FRAG,
    SCOPE, TEXT, TAG, THROATCUT, TOP, U0, U1, WALKCUT,
    frame, front_existing, line_data, road_edge, road_frag_name, road_fragments, road_patches, root_of,
)

def check_dorm19_vehicle_entry(scene,layers):
    v=scene.view_layers[0];v.update()
    root=root_of(scene);f=frame(root);line=line_data(layers)
    c=bpy.data.collections[SCOPE];old,ids,roads=front_existing(scene,root,f)
    terrains=grade_surfaces(scene)
    a=c.objects[BLADE];frags=road_fragments(scene)
    assert (len(a.data.vertices),len(a.data.polygons))==(16,12)
    # Native, individually editable objects, including the exact visible text.
    assert all(o.parent==root and o.type in {"MESH","FONT"} and not(o.library or o.data.library) for o in c.objects)
    assert a.hide_render and a.hide_get(view_layer=v)
    assert len(frags)==2 and all(not o.hide_render for o in frags)
    modes=(root.modifiers[CUT],*(o.modifiers[THROATCUT] for o in terrains),
           *(o.modifiers[WALKCUT] for o in roads),old.modifiers[MASK])
    for mode in modes[:3]:
        assert mode.type=="BOOLEAN" and mode.solver=="EXACT" and mode.operation=="DIFFERENCE" and mode.object==a
    for m in modes:assert m.show_render and m.show_viewport
    index=old.vertex_groups[MASK].index
    assert ids=={v.index for v in old.data.vertices if any(k.group==index for k in v.groups)}
    assert modes[-1].invert_vertex_group and modes[-1].vertex_group==MASK
    patch_n=0;patch_retain=0
    for o,vs,loops,n,area,delta in road_patches(roads,f):
        cut=o.modifiers[WALKCUT];idx=o.vertex_groups[WALKCUT].index
        assert cut.type=="MASK" and cut.vertex_group==WALKCUT and cut.invert_vertex_group
        assert [m.type for m in o.modifiers[:2]]==["MASK","SOLIDIFY"]
        assert vs=={v.index for v in o.data.vertices if any(g.group==idx for g in v.groups)}
        q=c.objects[road_frag_name(o)]
        assert q["旧道路原件"]==o.name and len(q.data.polygons)==len(loops)==q["边界真实保留片数量"]
        assert abs(q["实际裁掉地表面积 m²"]-area)<1.e-8 and delta<2.e-8
        assert q.data.materials[0]==o.data.materials[0]
        for a0,b0 in zip(q.data.polygons,loops):
            v0=[f.local(q.matrix_world@q.data.vertices[i].co) for i in a0.vertices]
            assert len(v0)==len(b0) and max(abs(d-e) for p,r in zip(v0,b0) for d,e in zip(p,r))<5.e-5
        patch_n+=n;patch_retain+=len(loops)
    physical=trace(scene,[o for o in c.objects if o.type=="MESH" and not o.hide_render])
    paved=trace(scene,[c.objects[GROUND]])
    seams=0
    hull=trace(scene,[root])
    base=trace(scene,[*terrains,*roads])
    rows={};contact=passages=opening=asphalt=short_ramp=crossings=0
    for kind,(a0,b0) in (("出口",EXIT),("入口",INBOUND)):
        v0=(a0+b0)/2
        rows[kind]={"clear_width_model":round(b0-a0-.078,3),"model_only":True}
        # sampled swept volume from existing road through each independent
        # mouth. Closed booms are visible inside; no assertion about operation.
        for shift in (-.994,-.786,-.365,0.,.354,.813,.994):
            u=v0+shift
            rim,expect_z=road_edge(f,line,u)
            for hh in (.171,.445,1.149,1.849,2.147):
                for lo,hi in ((rim+2.475,rim+.22),(rim+.22,rim-.378),(rim-.380,8.124),(8.123,3.705),
                              (3.703,.828),(.828,.018),(.019,-.562)):
                    q,p,n,_,o,_=scene.ray_cast(v.depsgraph,f.p(u,lo,hh),-f.n,distance=lo-hi)
                    assert not q,(kind,u,lo,hi,hh,o.name if o else "",p)
                    passages+=1
            def down(d):
                ok,p,_,_,o,_=scene.ray_cast(v.depsgraph,f.p(u,d,.291),Vector((0.,0.,-1.)),distance=.60)
                assert ok
                return o.name,p.z
            for d in (rim+.090,rim+.246):
                n,z=down(d)
                assert "中北路" in n and abs(z-expect_z)<.0042,(kind,d,u,n,z,expect_z)
                asphalt+=1
            for d in (rim-.102,rim-.798,9.74,6.83,4.12,3.25,2.41,1.12,.298,.025,-.037):
                n,z=down(d)
                if n==TAG+"路坪局部水泥缝":
                    witness,q=paved(f.p(u,d,.302),f.p(u,d,-.097))
                    assert witness==GROUND and .003<q.z<.063 and 0<=z-q.z<.008,(kind,d,u,z,q)
                    seams+=1
                else:assert n==GROUND and .003<z<.063,(kind,d,u,n,z)
                contact+=1
            for d,z0 in ((-.204,.003),(-1.073,-.053),(-2.209,-.129),(-2.854,-.171)):
                n,z=down(d)
                assert n.startswith(TAG+kind+"可见灰路短入场坡") and abs(z-z0)<.0075,(kind,u,d,n,z,z0)
                assert not base(f.p(u,d,.221),f.p(u,d,z+.004))[0],(u,d,z)
                short_ramp+=1
            for h in (.284,.684,1.459,2.541,3.828,4.404):
                assert not hull(f.p(u,.346,h),f.p(u,DEPTH+.051,h))[0],(kind,u,h)
                n,p=physical(f.p(u,.102,h),f.p(u,DEPTH-.015,h))
                # The points below exclude the intentionally closed bar and
                # the over-gate panels. First hit is the dark end witness.
                assert n.startswith(TAG+kind+"未见车库内段暗景") and abs(f.local(p)[1]-(DEPTH+.006))<.001,(kind,u,h,n,p)
                opening+=1
            for du in (-.019,.029):
                nm,z_minus=down(rim+du)
                crossings+=1
                assert abs(z_minus-expect_z)<.0036,(kind,u,du,nm,z_minus,expect_z)
    for u in (EXIT[1]+.096,(EXIT[1]+INBOUND[0])*.5,INBOUND[0]-.104):
        for h in (.151,.899,1.99,3.44,4.119):
            n,p=physical(f.p(u,.612,h),f.p(u,-.122,h))
            assert n.startswith(TAG+"原洞间暖赭色真实通地柱墙"),(u,h,n,p)
            n,p=hull(f.p(u,.612,h),f.p(u,-.122,h))
            assert n==root.name and abs(f.local(p)[1])<.0002
    signs={o.data.body:o for o in c.objects if o.type=="FONT"}
    assert set(signs)=={t for t,*_ in TEXT}
    sizes={word:(w,h) for word,_,_,h,w,_,_ in TEXT}
    for label,o in signs.items():
        assert o.data.font.packed_file
        assert o.matrix_world.to_3x3().col[2].normalized().dot(f.n)>.9999
        e=o.evaluated_get(v.depsgraph);m=e.to_mesh()
        try:
            assert len(m.polygons)>15,(label,len(m.polygons))
            u,d,z=zip(*(f.local(e.matrix_world@p.co) for p in m.vertices))
            w,h=sizes[label]
            assert abs(max(u)-min(u)-w)<.001 and abs(max(z)-min(z)-h)<.001,(label,w,h,max(u)-min(u),max(z)-min(z))
        finally:e.to_mesh_clear()
    assert f.local(signs["车场出口"].matrix_world.translation)[0]<EXIT[1]
    assert f.local(signs["禁止驶入"].matrix_world.translation)[0]<EXIT[1]
    assert f.local(signs["入口"].matrix_world.translation)[0]>INBOUND[0]

    # Restore masks only for the proof. Compare actual retained geometry,
    # not just the unchanged datablock fingerprint.
    arch=(root,*root.children)
    outside_hull=[]
    for i in range(62):
        u=.14+.747*i
        for h in (.20,.733,1.461,2.458,3.719,4.723,5.905,6.588,15.39,24.38,41.328,44.68):
            if u<10.90 and h<5.070:continue
            outside_hull.append((f.p(u,1.54,h),f.p(u,-.204,h)))
    outside_road=[]
    for u in (-3.71,-2.632,-1.208,11.28,12.39,14.74,17.28,22.65,27.95,39.42):
        for d in (.317,1.90,9.28,11.27,12.43,13.49,14.59,15.80,16.49,18.37,20.15):
            outside_road.append((f.p(u,d,.292),f.p(u,d,-.147)))
    archived={o.name:o['旧道路原件'] for o in frags}
    scope=(arch,(*terrains,*roads,*frags))
    groups=(outside_hull,outside_road)
    tests=[]
    for objs,points in zip(scope,groups):
        fn=trace(scene,objs)
        tests.append([(archived.get(n,n),p) for n,p in (fn(*q) for q in points)])
    restored=0
    try:
        for m in modes:m.show_viewport=False;m.show_render=False
        for o in frags:o.hide_render=True
        v.update()
        previous=trace(scene,[root])
        for a0,b0 in (EXIT,INBOUND):
            for i in (.22,.51,.78):
                u=a0+i*(b0-a0)
                for h in (.512,1.386,2.867,4.102):
                    n,p=previous(f.p(u,.318,h),f.p(u,-.153,h))
                    assert n==root.name and abs(f.local(p)[1])<.0002
                    restored+=1
        for objs,pts,target in zip(scope,groups,tests):
            fn=trace(scene,objs)
            assert all(eq(fn(*p),q) for p,q in zip(pts,target))
    finally:
        for m in modes:m.show_viewport=True;m.show_render=True
        for o in frags:o.hide_render=False
        v.update()
    return dict(portals_north_exit_south_entry=rows,local_road_quads_masked=patch_n,
                exact_retained_road_fragments=patch_retain,connected_paving=contact,
                verified_main_road_surface=asphalt,join_elevation_samples=crossings,
                supported_concrete_seams=seams,
                open_sections_below_lintels=opening,short_exposed_grades=short_ramp,
                trip_volume_segments=passages,signs=len(signs),center_jamb_support=15,
                original_wall_restored=restored,retained_outside_samples=sum(map(len,groups)),
                mesh_batches=sum(o.type=="MESH" and not o.hide_render for o in c.objects),
                no_unknown_interior=True)
