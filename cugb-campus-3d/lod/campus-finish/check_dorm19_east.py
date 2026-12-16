"""One-Building readback QA and v50 baseline checks for the east upper wall."""
from collections import Counter
import json
from pathlib import Path
import sys

import bpy
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_teaching_lane import core_signature
from refine_dorm19_arcades import SIDES, TOP, SITED_WEST_WALL, _surface, check_dorm19_arcades, geometry_signature, root_of
from refine_dorm19_east import (
    MARK,MASK,PAIR_COUNT,PIERS,ROOF,ROWS,SCOPE,START,STEP,VG,Z_MIN,
    apply_dorm19_east,east_windows,frame,generic,panels,read_layers,
)


def _p(o,q):
    return tuple(sorted(tuple(round(k,6) for k in o.data.vertices[i].co) for i in q.vertices))


def mesh_faces(o,dep):
    e=o.evaluated_get(dep)
    return Counter(_p(e,q) for q in e.data.polygons)


def masks(o):
    a={group.index:set() for group in o.vertex_groups}
    for v in o.data.vertices:
        for g in v.groups:a[g.group].add(v.index)
    return {g.name:a[g.index] for g in o.vertex_groups}


def bvh_set(nodes,dep):
    results={}
    for o in nodes:
        if o.type!="MESH" or o.hide_render or o.hide_viewport:continue
        tree=_surface(o,dep)
        if tree:results[o.name]=tree
    return results


def cast(vols,a,b):
    a,b=Vector(a),Vector(b)
    d=b-a
    unit=d.normalized()
    hits=[]
    for name,tree in vols.items():
        h=tree.ray_cast(a,unit,d.length)
        if h[0] is not None:hits.append((h[3],name))
    return min(hits) if hits else (None,"")


def side(vols,f,u,z,d0=1.65,d1=-.035):
    t,where=cast(vols,f.p(u,d0,z),f.p(u,d1,z))
    return where,round(d0-t,6) if t is not None else None


def check_dorm19_east(scene,layers):
    r=root_of(scene)
    col=bpy.data.collections[SCOPE]
    assert len(col.objects)==23 and not col.children
    f,fs=frame(layers)
    assert geometry_signature(r)==col["原体量签名"] and len(r.data.vertices)==24
    o=generic(r)
    m=o.modifiers[MASK]
    assert m.vertex_group==VG and m.type=="MASK" and m.invert_vertex_group and not m.use_smooth
    assert m.show_render and m.show_viewport and not o.hide_render and not o.hide_viewport
    touches=east_windows(o,fs)
    assert len(touches)==120==col["东高段停显旧窗"]
    groups=masks(o)
    assert groups[VG]=={i for values in touches.values() for i in values}
    assert not any(x & groups[VG] for n,x in groups.items() if n!=VG)
    v=scene.view_layers[0]
    v.update()
    dp=v.depsgraph
    current=mesh_faces(o,dp)
    try:
        m.show_viewport=False
        v.update()
        off=mesh_faces(o,dp)
        assert not current-off and off-current==Counter(_p(o,o.data.polygons[i]) for i in touches)
    finally:
        m.show_viewport=True
        v.update()
    assert current==mesh_faces(o,dp)
    local=bvh_set(col.objects,dp)
    assert len(local)==len(col.objects)
    xyz=[]
    for ob in col.objects:
        assert ob.parent==r and ob.type=="MESH" and len(ob.data.materials)==1 and ob[MARK]
        assert not ob.library and not ob.data.library and "门" not in ob.name
        assert not ob.hide_render and not ob.hide_viewport and not ob.modifiers
        for pos in (ob.matrix_world@vert.co for vert in ob.data.vertices):
            u=(pos-f.a).dot(f.v)
            d=(pos-f.a).dot(f.n)
            assert -.002<u<f.w+.002 and -.048<d<1.09 and Z_MIN-.001<pos.z<ROOF,(ob.name,u,d,pos.z)
            xyz.append((u,d,pos.z))
    assert abs(min(z for u,d,z in xyz)-Z_MIN)<.001
    windows=0
    pair_depth=0
    transoms=0
    for j,mid,a,b in panels():
        for row in (0,4,8,9):
            z=START+STEP*row
            u=a+(b-a)*.41
            k,d=side(local,f,u,z+1.620)
            assert k.startswith("学19外东 · 成对亮白框蓝灰封窗 · 玻璃") and d>.8,(j,mid,row,k,d)
            windows+=1
            k,d2=side(local,f,u,z+1.647+.264)
            assert k=="学19外东 · 白框短上亮横梃" and d2>d,(j,row,k,d,d2)
            transoms+=1
            if not mid and j<PAIR_COUNT:
                m_u=(PIERS[j]+PIERS[j+1])*.5
                k,d1=side(local,f,m_u,z+1.6)
                assert k=="学19外东 · 双联中分深灰竖肋" and d-d1>.073,(j,k,d,d1)
                k,d1=side(local,f,PIERS[j],z+1.49)
                assert k=="学19外东 · 双联组分隔橙砖竖墩" and d-d1>.22,(j,k,d,d1)
                pair_depth+=1
    # The open-through volumes are checked as geometry, not from a render.
    vols=bvh_set([r,*r.children],dp)
    openings=0
    known_west_corners=0
    contacts=0
    ground=scene.objects.get("OSM 校园地表")
    bground=_surface(ground,dp) if ground else None
    for name,(x0,x1,y0,y1,cy,cx) in SIDES.items():
        top=TOP[name]
        ys=(y0+.42,y0+1.3,(y0+cy)*.5,(cy+y1)*.5,y1-.38)
        if name=="西" and SITED_WEST_WALL in vols:
            # The on-site west orange return closes the two legacy
            # station lines nearest the court. Verify the closed wall
            # physically and the retained passage at distinct points from
            # the primary arcade test. East station lines stay unchanged.
            wall={SITED_WEST_WALL:vols[SITED_WEST_WALL]}
            for y in ys[-2:]:
                for z in (.22,1.20,2.34,top-.19):
                    a,b=(x0,y,z),(x1,y,z)
                    assert cast(wall,a,b)[1]==cast(wall,b,a)[1]==SITED_WEST_WALL
                    known_west_corners+=2
            ys=(*ys[:3],cy-1.034,cy+.928)
        for y in ys:
            for z in (.22,1.20,2.34,top-.19):
                a,b=(x0,y,z),(x1,y,z)
                assert not cast(vols,a,b)[1] and not cast(vols,b,a)[1],(name,y,z)
                openings+=2
        column=scene.objects.get(f"B012 · 架空 {name} · 裸方柱")
        assert column and column.parent==r and column.name in vols
        assert abs(min((column.matrix_world@vv.co).z for vv in column.data.vertices)+.027)<.0002
        for x in cx:
            p=vols[column.name].ray_cast((x,cy,.03),(0,0,-1),.14)[0]
            assert p is not None
            if bground is not None:
                ground_p=bground.ray_cast((x,cy,.12),(0,0,-1),.21)[0]
                assert ground_p is not None and p.z<ground_p.z<.03,(name,x,p.z,ground_p)
            contacts+=1
    return dict(east_span_m=round(f.w,3),facade_base_m=Z_MIN,editable_meshes=len(local),
                old_east_upper_only_quads=len(touches),paired_bay_groups=PAIR_COUNT,
                individual_bay_columns=2*PAIR_COUNT+1,balcony_rows=ROWS,
                bright_glass_probes=windows,transom_probes=transoms,pier_recess_probes=pair_depth*2,
                open_through_bidirectional_rays=openings,retained_column_feet=contacts,
                west_field_corner_closed_probes=known_west_corners,checked_real_campus_ground=bground is not None)


def profile(vols,fs):
    report={}
    for i,f in enumerate(fs):
        yy=(.21,1.37,2.21,4.66,7.86,10.61,12.91,13.62) if i==4 else (.21,1.37,2.21,4.66,8.57,13.62,19.71,30.83,42.4)
        for q in (.135,.27,.43,.64,.85):
            for z in yy:report[i,q,z]=side(vols,f,q*f.w,z,1.8,-.076)
    return report


def original_modifiers(o):
    return tuple((m.type,m.name,m.show_render,m.show_viewport,
                  getattr(m,"vertex_group",None), getattr(m,"invert_vertex_group",None),
                  getattr(getattr(m,"object",None),"name",None),getattr(m,"operation",None))
                 for m in o.modifiers if m.name!=MASK)


def compare_v50(scene,layers):
    from refine_dorm19_lintels import check_dorm19_lintels
    from refine_dorm19_street import check_dorm19_street
    from refine_dorm19_west import check_dorm19_west
    v=scene.view_layers[0];v.update();dp=v.depsgraph
    r=root_of(scene);o=generic(r)
    xs={p.name:p for p in (r,*r.children)}
    keymaps={p.name:core_signature(p) for p in xs.values()}
    mods={p.name:original_modifiers(p) for p in xs.values()}
    oldgroups=masks(o)
    originals=mesh_faces(o,dp)
    _,fs=frame(layers)
    objs={p.get("档案编号") for p in scene.objects if p.get("档案编号")}
    priors=profile(bvh_set(list(xs.values()),dp),fs)
    fns=(check_dorm19_arcades,check_dorm19_lintels,check_dorm19_street,check_dorm19_west)
    checks=[f(scene,layers) for f in fns]
    c=apply_dorm19_east(scene,None,layers)
    v.update()
    report=check_dorm19_east(scene,layers)
    assert keymaps=={p.name:core_signature(p) for p in xs.values()}
    assert mods=={p.name:original_modifiers(p) for p in xs.values()}
    assert oldgroups=={k:h for k,h in masks(o).items() if k!=VG}
    assert objs=={p.get("档案编号") for p in scene.objects if p.get("档案编号")}
    new=profile(bvh_set([r,*r.children],dp),fs)
    diffs={str(k):(priors[k],new[k]) for k in new if new[k]!=priors[k]}
    assert not diffs,diffs
    assert checks==[f(scene,layers) for f in fns]
    mask=o.modifiers[MASK]
    nodes=list(c.objects)
    try:
        mask.show_viewport=False
        for p in nodes:p.hide_viewport=True
        v.update()
        assert mesh_faces(o,dp)==originals and not any(p.visible_get(view_layer=v) for p in nodes)
    finally:
        mask.show_viewport=True
        for p in nodes:p.hide_viewport=False
        v.update()
    report.update(v50_original_b012_objects=len(xs),stable_archive_ids=len(objs),
                  lower_and_other_side_observations_unchanged=len(priors),
                  original_arcade_lintels_north_west_checks_unchanged=True,clean_reversibility=True)
    return report


if __name__=="__main__":
    a=sys.argv[sys.argv.index("--")+1:]
    assert len(a) in (1,2) and (len(a)==1 or a[1]=="--baseline")
    fn=compare_v50 if len(a)==2 else check_dorm19_east
    print("DORM19_EAST_READBACK",json.dumps(fn(bpy.context.scene,read_layers(a[0])),ensure_ascii=False))
