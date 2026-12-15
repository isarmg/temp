"""Re-openable geometry QA for the corrected eastern courtyard return."""
from __future__ import annotations
from pathlib import Path
import json,sys
import bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_dorm19_south_entry import eq,read,trace
from refine_dorm19_south_east_return import (
    AIR,ARCADES,AXES,BASE_CUT,BASE_RECESS,BLADE,CUT,DARK_BAND,END_FACE,END_X,END_Z,
    LEVELS,MASK,PIPES,SCOPE,TAG,WIDTH,X0,X1,Z0,Z1,TRIM,TRIM_BLADE,
    Return,end_plinth,frame,old_geometry,root_of,
)

def controls(r,f):
    for u in (.197,.646,1.178,1.361,19.260):
        for i in range(21):
            z=.232+i*2.014
            if z>=3.83 or u<1.38:
                yield "边界余量",f.p(u,1.20,z),f.p(u,-.146,z)
    for i in range(26):
        u=.30+i*.732
        for z in (12.308,13.184,15.704,18.391,24.008,31.622,41.359,44.561):
            yield "以上未动",f.p(u,1.24,z),f.p(u,-.141,z)
    pts=[r.matrix_world@v.co for v in r.data.vertices[:12]]
    for k in range(12):
        if k==4:continue
        f2=Return(pts[k],pts[(k+1)%12])
        for i in range(15):
            u=(i+.5)/15*f2.w
            for z in (.169,.976,2.224,3.599,4.641,5.276,6.529,8.05,13.231,18.08,26.02,33.07,43.281):
                yield "原南门与其它面",f2.p(u,1.23,z),f2.p(u,-.143,z)

def check_dorm19_south_east_return(scene,layers=None):
    v=scene.view_layers[0];v.update()
    r=root_of(scene);f=frame(r);c=bpy.data.collections[SCOPE]
    blade,trim,base=(c.objects[n] for n in (BLADE,TRIM_BLADE,BASE_RECESS))
    wall,masks,slices=old_geometry(r,f);plinth=end_plinth(r)
    additions={o for o in c.objects if o not in {blade,trim,base}}
    panel=c.objects[TAG+"同一暖赭墙的浅覆层"]
    tail=c.objects[END_FACE];band=c.objects[DARK_BAND]
    assert all(o.hide_render and o.hide_get(view_layer=v) for o in (blade,trim,base))
    assert (len(blade.data.vertices),len(blade.data.polygons))==(144,108)
    assert all(o.type=="MESH" and o.parent==r and not(o.library or o.data.library) for o in c.objects)
    assert tail.data.materials[0]==panel.data.materials[0]==wall.data.materials[0]
    assert min((tail.matrix_world@p.co).z for p in tail.data.vertices)>=END_Z-.0001
    assert max((band.matrix_world@p.co).z for p in band.data.vertices)<Z1
    ms=[]
    for o,key,target in [(r,CUT,blade),(wall,CUT,blade),(panel,CUT,blade),(plinth,BASE_CUT,base),*((o,TRIM,trim) for o in slices)]:
        q=o.modifiers[key];assert q.type=="BOOLEAN" and q.object==target and q.operation=="DIFFERENCE" and q.solver=="EXACT"
        ms.append(q)
    old_blocks=0
    for o,idx in masks.items():
        m=o.modifiers[MASK];g=o.vertex_groups[MASK]
        assert m.type=="MASK" and m.vertex_group==MASK and m.invert_vertex_group
        assert set(idx)=={p.index for p in o.data.vertices if any(g.index==z.group for z in p.groups)}
        ms.append(m);old_blocks+=len(idx)//8
    assert old_blocks==c["旧件数"] and all(m.show_render and m.show_viewport for m in ms)
    assert sum(m.type=="BOOLEAN" and m.object in bpy.data.collections[ARCADES].objects[:] for m in r.modifiers)==2
    structural=trace(scene,[r,wall,panel,tail]);skin=trace(scene,[panel]);lower=trace(scene,[tail]);slot=trace(scene,[band])
    all_visible=trace(scene,{r,*r.children})
    panes=trace(scene,[o for o in c.objects if o.name.startswith(TAG+"窗格明暗玻璃")])
    sill=trace(scene,[c.objects[TAG+"浅雾灰窗台"]])
    depth=sills=piers=0
    for lo,hi in LEVELS:
        for u,w in zip(AXES,WIDTH):
            for rel,dz in ((-.318,.193),(-.023,.530),(.319,.862)):
                x,z=u+w*rel,lo+(hi-lo)*dz
                assert not structural(f.p(x,.526,z),f.p(x,-.254,z))[0],(x,z)
                n,p=structural(f.p(x,-.284,z),f.p(x,-.402,z))
                assert n==r.name and abs(f.local(p)[1]+.312)<.00012,(x,z,n,p)
                n,p=panes(f.p(x,.084,z),f.p(x,-.234,z))
                assert n and abs(f.local(p)[1]+.128)<.00012,(x,z,n,p)
                depth+=1
            n,p=sill(f.p(u,.347,lo-.019),f.p(u,-.173,lo-.019))
            assert n and abs(f.local(p)[1]-.223)<.00012
            assert skin(f.p(u,.278,lo-.025),f.p(u,-.078,lo-.025))[0],(u,lo)
            sills+=1
        for k in (0,2,4):
            midpoint=(AXES[k]+WIDTH[k]/2+AXES[k+1]-WIDTH[k+1]/2)*.5
            for p in (.28,.51,.73):
                z=lo+(hi-lo)*p
                n,q=skin(f.p(midpoint,.321,z),f.p(midpoint,-.078,z))
                assert n and abs(f.local(q)[1]-.145)<.00012
                piers+=1
    # These exact points were through a template's sheared lower glazing
    # or the false 3-pane window. Require the actual first visible wall.
    removed_ghosts=tail_points=narrow=0
    for u in (15.33,15.77,16.62,17.44,17.913,18.85,19.09):
        for z in (.084,.412,1.03,1.611,2.25,2.814,3.19,3.79,4.13,4.49,4.733):
            n,p=all_visible(f.p(u,1.129,z),f.p(u,-.178,z))
            assert n==tail.name and abs(f.local(p)[1]-.145)<.00012,(u,z,n,p)
            tail_points+=1
            if 15.3<u<18.0 and 4.13<=z<=4.733:removed_ghosts+=1
    at_ochre_jamb=0
    for u in (12.171,12.233,12.337):
        for z in (.162,1.263,2.241,3.557):
            n,p=all_visible(f.p(u,.610,z),f.p(u,-.127,z))
            assert n==tail.name and abs(f.local(p)[1]-.145)<.00012,(u,z,n,p)
            at_ochre_jamb+=1
    for z in (4.624,5.35,6.175,8.19,10.97,11.64):
        n,p=slot(f.p(16.145,.331,z),f.p(16.145,.092,z))
        assert n and abs(f.local(p)[1]-.150)<.00012
        narrow+=1
    ac=trace(scene,[c.objects[TAG+"有据的凸出空调外机"]])
    mounts=trace(scene,[c.objects[TAG+"撑回砖面的外机座"]])
    acn=0
    for k,j,off in AIR:
        x=AXES[j]+off;z=max(LEVELS[k][0]-.48,Z0+.177)
        n,p=ac(f.p(x,.692,z+.183),f.p(x,.102,z+.183))
        assert n and abs(f.local(p)[1]-.465)<.00012
        for u in (x-.21,x+.21):
            n,p=mounts(f.p(u,.152,z-.093),f.p(u,.152,z+.018))
            assert n
        acn+=1
    pipe=trace(scene,[c.objects[TAG+"照片白色明管"]])
    pipe_clips=trace(scene,[c.objects[TAG+"明管贴墙小扣"]])
    anchored=0
    for x in PIPES:
        for z in (5.194,6.291,7.574,8.872,10.126,11.477):
            n,p=pipe_clips(f.p(x,.29,z),f.p(x,.103,z))
            assert n and abs(f.local(p)[1]-.216)<.00012
            assert skin(f.p(x,.302,z),f.p(x,.105,z))[0]
            n,p=pipe(f.p(x,.315,z+.060),f.p(x,.114,z+.060));assert n
            anchored+=1
    # Verify the windows remain visible in the real front assembly, not
    # just in an isolated glass datablock, and no lower template leaks.
    actual=0
    for a,b in LEVELS:
        z=a+(b-a)*.534
        for u in AXES:
            n,q=all_visible(f.p(u,.636,z),f.p(u,-.175,z))
            assert n.startswith(TAG+"窗格明暗玻璃"),(u,z,n,q)
            actual+=1
    G=trace(scene,[scene.objects["OSM 校园地表"]])
    foot=0
    for u in (12.68,13.22,14.02,15.11,16.04,17.21,18.18,19.11):
        n,p=G(f.p(u,.169,.21),f.p(u,.169,-.225))
        assert n and END_Z-.016<=p.z<=.045,(u,n,p)
        foot+=1
    candidates=list(controls(r,f));present=[all_visible(a,b) for _,a,b in candidates]
    invariants={};rewind=0
    try:
        for o in additions:o.hide_render=True
        for m in ms:m.show_viewport=False
        v.update()
        was=trace(scene,{r,*r.children})
        for (k,a,b),now in zip(candidates,present):
            past=was(a,b)
            assert eq(now,past),(k,f.local(a),now,past)
            invariants[k]=invariants.get(k,0)+1
        plain=trace(scene,[r,wall])
        for lo,hi in LEVELS:
            for u in AXES:
                n,p=plain(f.p(u,.331,(lo+hi)*.5),f.p(u,-.225,(lo+hi)*.5))
                assert n and f.local(p)[1]>.058
                rewind+=1
    finally:
        for o in additions:o.hide_render=False
        for m in ms:m.show_viewport=True
        v.update()
    from refine_dorm19_arcades import check_dorm19_arcades
    prior=check_dorm19_arcades(scene)
    assert prior["bidirectional_clear_rays"]==80
    return {"editable_meshes":len(additions),"new_window_recesses":18,"glass_and_hull_checks":depth,
            "true_window_global_ray":actual,"paired_window_piers":piers,"sill_contact":sills,
            "pipe_attachment":anchored,"ac_attachment":acn,"archived_boxes":old_blocks,
            "trimmed_end_old_plinth":True,"solid_ochre_end_probes":tail_points,
            "original_partial_window_probes_clear":removed_ghosts,"ochre_face_at_arcade_jamb":at_ochre_jamb,"narrow_dark_strip":narrow,"foot_contacts":foot,
            "boundary_template_batches":len(slices),"reversible_original_face_checks":rewind,
            "untouched_facade_checks":sum(invariants.values()),"untouched_by_group":invariants,
            "original_arcade_both_ways":prior["bidirectional_clear_rays"]}

if __name__=="__main__":
    path=sys.argv[sys.argv.index("--")+1] if "--" in sys.argv else None
    print("DORM19_EAST_CORRECTED",json.dumps(check_dorm19_south_east_return(bpy.context.scene,read(path) if path else None),ensure_ascii=False))
