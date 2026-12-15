"""Actual Blender return QA, additive with B012 south-door and arcade QA."""
from __future__ import annotations
from pathlib import Path
import json
import sys
import bpy
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_dorm19_south_entry import eq,read,trace
from refine_dorm19_south_east_return import (
    AIR,ARCADES,AXES,BLADE,CUT,LEVELS,MASK,PIPES,SCOPE,TAG,WIDTH,X0,X1,Z0,Z1,
    TRIM,TRIM_BLADE,Return,frame,old_geometry,root_of,
)

def generated_controls(root,f):
    for u in (.291,1.27,3.52,4.71,4.99,18.948):
        for j in range(24):
            z=.381+1.791*j
            yield "sides",f.p(u,1.80,z),f.p(u,-.162,z)
    for u in range(1,19):
        for z in (.353,1.478,2.539,3.603,4.704,12.06,12.812,14.77,21.46,29.33,38.51,43.83):
            yield "upper_and_arcade",f.p(u,1.92,z),f.p(u,-.142,z)
    points=[root.matrix_world@v.co for v in root.data.vertices[:12]]
    for i in (0,1,2,3,5,6,7,8,9,10,11):
        side=Return(points[i],points[(i+1)%12])
        for j in range(15):
            u=(j+.5)*side.w/15
            for z in (.243,1.24,2.624,3.781,4.534,5.153,6.61,8.23,12.86,18.21,26.23,38.01,43.287):
                yield "other",side.p(u,1.13,z),side.p(u,-.132,z)


def check_dorm19_south_east_return(scene,layers=None):
    view=scene.view_layers[0];view.update()
    r=root_of(scene); f=frame(r)
    col=bpy.data.collections[SCOPE]
    c=col.objects[BLADE]
    wall,masks,slices=old_geometry(r,f)
    panel=col.objects[TAG+"同一暖赭墙的浅覆层"]
    assert c.hide_render and c.hide_get(view_layer=view)
    assert (len(c.data.vertices),len(c.data.polygons))==(72,54)
    assert all(o.type=="MESH" and o.parent==r and not(o.library or o.data.library) for o in col.objects)
    assert panel.data.materials[0]==wall.data.materials[0]
    trim=col.objects[TRIM_BLADE]
    assert trim.hide_render and trim.hide_get(view_layer=view)
    pieces={o for o in col.objects if o not in {c,trim}}
    assert all((o.matrix_world@v.co).z>=Z0-.00010 for o in pieces for v in o.data.vertices)
    mods=[]
    for o in (r,wall,panel):
        m=o.modifiers[CUT]
        assert m.type=="BOOLEAN" and m.object==c and m.operation=="DIFFERENCE" and m.solver=="EXACT"
        mods.append(m)
    for o in slices:
        m=o.modifiers[TRIM]
        assert m.type=="BOOLEAN" and m.object==trim and m.operation=="DIFFERENCE" and m.solver=="EXACT"
        mods.append(m)
    raw_block_count=0
    for o,ids in masks.items():
        m=o.modifiers[MASK]
        g=o.vertex_groups[MASK]
        assert m.type=="MASK" and m.vertex_group==MASK and m.invert_vertex_group
        assert set(ids)=={v.index for v in o.data.vertices if any(q.group==g.index for q in v.groups)}
        raw_block_count+=len(ids)//8; mods.append(m)
    assert raw_block_count==col["旧件数"] and all(m.show_viewport and m.show_render for m in mods)
    assert sum(m.type=="BOOLEAN" and m.object in bpy.data.collections[ARCADES].objects[:]
               for m in r.modifiers)==2
    built=trace(scene,[r,wall,panel])
    glass=trace(scene,[o for o in col.objects if o.name.startswith(TAG+"窗格明暗玻璃")])
    sidewall=trace(scene,[panel])
    sill=trace(scene,[col.objects[TAG+"浅雾灰窗台"]])
    scan=seat=0
    for row,(a,b) in enumerate(LEVELS):
        for u in AXES:
            for dx,z in ((-.587,a+.201),(.227,a+(b-a)*.65),(.782,b-.401)):
                # Interior of a glass subpane, not aligned to a sash.
                x=u+dx
                n,p=built(f.p(x,.572,z),f.p(x,-.270,z))
                assert not n,(row,x,z,n,p)
                n,p=built(f.p(x,-.288,z),f.p(x,-.402,z))
                assert n==r.name and abs(f.local(p)[1]+.312)<.00008,(x,z,n,p)
                n,p=glass(f.p(x,.084,z),f.p(x,-.276,z))
                assert n and abs(f.local(p)[1]+.128)<.00008,(x,z,n,p)
                scan+=1
            n,p=sill(f.p(u,.314,a-.019),f.p(u,-.17,a-.019))
            assert n and abs(f.local(p)[1]-.223)<.00010
            assert sidewall(f.p(u,.293,a-.025),f.p(u,-.10,a-.025))[0]
            seat+=1
    pip=trace(scene,[col.objects[TAG+"照片白色明管"]])
    pipebolts=trace(scene,[col.objects[TAG+"明管贴墙小扣"]])
    lines=0
    for u in PIPES:
        for h in (5.194,6.291,7.574,8.872,10.126,11.477):
            n,p=pip(f.p(u,.463,h),f.p(u,.099,h))
            assert n and .213<f.local(p)[1]<.223
            n,p=pipebolts(f.p(u,.305,h),f.p(u,.117,h))
            assert n and abs(f.local(p)[1]-.194)<.0001
            assert sidewall(f.p(u,.291,h),f.p(u,-.083,h))[0]
            lines+=1
    ac=trace(scene,[col.objects[TAG+"有据的凸出空调外机"]])
    attached=0
    for k,j,offset in AIR:
        x,z=AXES[j]+offset,LEVELS[k][0]-.51
        n,p=ac(f.p(x,.71,z+.217),f.p(x,.101,z+.217))
        assert n and abs(f.local(p)[1]-.485)<.0001
        n,p=ac(f.p(x,.094,z+.217),f.p(x,.193,z+.217))
        assert n and abs(f.local(p)[1]-.141)<.0001
        assert sidewall(f.p(x,.298,z+.217),f.p(x,.106,z+.217))[0]
        attached+=1
    objects={r,*r.children}
    cmp={kind:0 for kind in ("sides","upper_and_arcade","other")}
    newer=trace(scene,objects)
    unaffected=list(generated_controls(r,f))
    # Capture all other wall hits, including the newer central entrance.
    after=[newer(a,b) for _,a,b in unaffected]
    restored=0
    try:
        for o in pieces:o.hide_render=True
        for m in mods:m.show_viewport=False
        view.update()
        old=trace(scene,objects)
        for (kind,a,b),sample in zip(unaffected,after):
            assert eq(sample,old(a,b)),(kind,f.local(a),sample,old(a,b))
            cmp[kind]+=1
        old_solid=trace(scene,[r,wall])
        for u in AXES:
            for z0,z1 in LEVELS:
                n,p=old_solid(f.p(u,.41,(z0+z1)*.5),f.p(u,-.255,(z0+z1)*.5))
                assert n and f.local(p)[1]>.059
                restored+=1
    finally:
        for o in pieces:o.hide_render=False
        for m in mods:m.show_viewport=True
        view.update()
    from refine_dorm19_arcades import check_dorm19_arcades
    prior=check_dorm19_arcades(scene)
    assert prior["bidirectional_clear_rays"]==80
    return {"editable_meshes":len(pieces),"new_window_recesses":9,"glass_and_hull_checks":scan,
            "sill_contact":seat,"pipe_attachment":lines,"ac_attachment":attached,"archived_boxes":raw_block_count,"crossing_batches_preserved_below":len(slices),
            "reversible_original_face_checks":restored,"untouched_facade_checks":sum(cmp.values()),
            "untouched_by_group":cmp,"original_arcade_both_ways":prior["bidirectional_clear_rays"]}

if __name__=="__main__":
    path=sys.argv[sys.argv.index("--")+1] if "--" in sys.argv else None
    print("DORM19_EAST_RETURN_REOPEN",json.dumps(check_dorm19_south_east_return(bpy.context.scene,read(path) if path else None),ensure_ascii=False))
