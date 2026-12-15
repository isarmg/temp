"""Post-open QA for the B013 south entrance and v51 source comparison."""
from collections import Counter
import json
from pathlib import Path
import sys

import bpy
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_teaching_lane import core_signature
from refine_dorm19_arcades import _surface
from refine_dorm18_south import (
    A,B,APRON_BOTTOM,APRON_FRONT,APRON_TOP,CLOSED,CUT,CUT_COLS,CUT_COLS_MOD,CUT_MOD,DEPTH,HEIGHT_LIMIT,LAND_FRONT,LOW,MARK,MASK,N,OPEN,
    PLATFORM,RIGHT,ROOF,RUN,SCOPE,SILL,SKY_TOP,STAIR_FRONT,VG,WELL_BACK,WELLS,XBAYS,
    apply_dorm18_south,frame,old_lower,read_layers,root_of,
)


def ray(vols,start,end):
    start,end=Vector(start),Vector(end)
    dr=end-start
    hits=[]
    for key,vol in vols.items():
        h=vol.ray_cast(start,dr.normalized(),dr.length)
        if h[0] is not None:hits.append((h[3],key,h[0]))
    return min(hits,key=lambda h:h[:2]) if hits else (None,"",None)


def volumes(objects,dep):
    out={}
    for o in objects:
        if o.type!="MESH" or o.hide_viewport or o.hide_render:continue
        tree=_surface(o,dep)
        if tree:out[o.name]=tree
    return out


def baked_polys(obj,dp):
    o=obj.evaluated_get(dp)
    def key(p):
        return tuple(sorted(tuple(round(k,6) for k in o.data.vertices[i].co) for i in p.vertices))
    return Counter(key(p) for p in o.data.polygons)


def check_dorm18_south(scene,data):
    r=root_of(scene)
    f,fs=frame(data)
    c=bpy.data.collections[SCOPE]
    v=scene.view_layers[0]
    v.update();dp=v.depsgraph
    assert len(c.objects)==49 and not c.children and not any(o.library or o.data.library for o in c.objects)
    for k in (CUT,CUT_COLS):
        o=c.objects[k]
        assert o.parent==r and o.type=="MESH" and o.hide_render and o.hide_get(view_layer=v)
    assert r.modifiers[CUT_MOD].object==c.objects[CUT] and r.modifiers[CUT_MOD].operation=="DIFFERENCE"
    replaced,old_col=old_lower(r,f)
    assert old_col.modifiers[CUT_COLS_MOD].object==c.objects[CUT_COLS]
    assert int(c["南面原旧饰件可关闭遮罩块数"])==sum(len(i)//8 for i in replaced.values())==655
    for name,ids in replaced.items():
        o=scene.objects[name]
        assert o.modifiers[MASK].show_render and o.modifiers[MASK].show_viewport
        group=o.vertex_groups[VG]
        active={i.index for i in o.data.vertices if any(g.group==group.index for g in i.groups)}
        assert active==set(ids)
        # Upper and lower evidence cover disjoint parts of the same original meshes.
        from refine_dorm18_upper import GROUP as UPPER_GROUP, MODIFIER as UPPER_MODIFIER
        upper = o.modifiers.get(UPPER_MODIFIER)
        if upper is not None and upper.show_viewport:
            assert upper.type == "MASK" and upper.vertex_group == UPPER_GROUP and upper.invert_vertex_group
            upper_group = o.vertex_groups[UPPER_GROUP]
            above = {v.index for v in o.data.vertices if any(g.group == upper_group.index for g in v.groups)}
            assert len(above) % 8 == 0 and not active.intersection(above)
            active |= above
        from refine_dorm18_canopy_row import GROUP as ROW_GROUP, MODIFIER as ROW_MODIFIER, group_vertices
        row = o.modifiers.get(ROW_MODIFIER)
        if row is not None and row.show_viewport:
            assert row.type == "MASK" and row.vertex_group == ROW_GROUP and row.invert_vertex_group
            separate = group_vertices(o, ROW_GROUP)
            assert len(separate) % 8 == 0 and not (active & separate)
            active |= separate
        assert len(o.evaluated_get(dp).data.polygons)==len(o.data.polygons)-6*(len(active)//8)
    for o in c.objects:
        assert o.parent==r and o[MARK] and o.type=="MESH"
        if o.name in {CUT,CUT_COLS}:continue
        assert len(o.data.materials)==1 and not o.hide_viewport and not o.hide_render and not o.modifiers
        for p in (o.matrix_world@vv.co for vv in o.data.vertices):
            u,d=(p-f.a).dot(f.v),(p-f.a).dot(f.n)
            pad=o.name=="南门 · 仅门阶下和前方的局部灰坪"
            assert -.003<u<f.w+.003 and WELL_BACK-.095<d<(APRON_FRONT+.002 if pad else STAIR_FRONT+.075),(o.name,u,d,p.z)
            assert (APRON_BOTTOM-.001 if pad else LOW-.006)<p.z<HEIGHT_LIMIT,(o.name,p.z)
    geo=volumes(c.objects,dp)
    assert len(geo)==len(c.objects)-2
    stair_geo={k:geo[k] for k in ("南门 · 六级实地灰石宽阶","南门 · 台阶浅灰整石盖面",
                                  "南门 · 深退入口顶平台","南门 · 每级灰条踏鼻阴缝")}
    stairs=0
    rise=(PLATFORM-LOW)/N
    for u in (A+.4,(A+B)*.5,B-.41):
        for i in range(1,N+1):
            d=STAIR_FRONT-(i-.5)*RUN
            _,name,p=ray(stair_geo,f.p(u,d,1.68),f.p(u,d,LOW-.061))
            assert name=="南门 · 台阶浅灰整石盖面" and abs(p.z-(LOW+i*rise))<.001,(i,name,p)
            stairs+=1
        _,name,p=ray(stair_geo,f.p(u,LAND_FRONT-.055,1.7),f.p(u,LAND_FRONT-.055,LOW-.061))
        assert name=="南门 · 深退入口顶平台" and abs(p.z-PLATFORM)<.001
    pad_geo={k:t for k,t in geo.items() if k=="南门 · 仅门阶下和前方的局部灰坪"}
    assert len(pad_geo)==1
    pad_contacts=0
    for u in (A+.4,(A+B)*.5,B-.41):
        for d in (STAIR_FRONT-.14,STAIR_FRONT+.12,APRON_FRONT-.055):
            _,name,p=ray(pad_geo,f.p(u,d,.24),f.p(u,d,APRON_BOTTOM-.045))
            assert name and p is not None and abs(p.z-APRON_TOP)<.001,(u,d,p)
            pad_contacts+=1
        d=STAIR_FRONT-.14
        _,name,touch=ray(stair_geo,f.p(u,d,APRON_BOTTOM-.045),f.p(u,d,.14))
        assert touch is not None and abs(touch.z-LOW)<.001 and LOW<APRON_TOP
        assert not ray(pad_geo,f.p(u,APRON_FRONT+.030,.2),f.p(u,APRON_FRONT+.030,APRON_BOTTOM-.060))[1]
    feet=0
    pad_geo={k:geo[k] for k in ("南门 · 双侧栏杆落脚方钢",)}
    for u in (A-.584+.158,B+.525-.157):
        for d in (STAIR_FRONT-.129,3.013,2.389,1.804,1.413):
            _,name,p=ray(stair_geo,f.p(u,d,1.68),f.p(u,d,LOW-.061))
            # Go upward from below pad into its actual underside.
            _,piece,foot=ray(pad_geo,f.p(u,d,LOW-.040),f.p(u,d,1.5))
            assert p is not None and piece and foot is not None and abs(p.z-foot.z-.009)<.001,(u,d,name,p,foot)
            feet+=1
    windows=0
    for a,b in XBAYS:
        u=a+.367*(b-a)
        for z in (1.938,4.801):
            _,name,_=ray(geo,f.p(u,1.221,z),f.p(u,-.061,z))
            assert name.startswith(("南墙低 · 真实立护栅","南墙低 · 原实见冷灰玻璃")),(u,z,name)
            windows+=1
    roof_rays=[]
    for a,b in WELLS:
        u=(a+b)*.5
        for d in (.18,.49,.97):
            _,name,p=ray(geo,f.p(u,d,5.637),f.p(u,d,SKY_TOP+.05))
            assert name=="南门 · 四方井深处的浅玻璃" and p.z>SILL+.22,(u,d,name,p)
            roof_rays.append(u)
    for k, (a,b) in enumerate(zip(WELLS,WELLS[1:])):
        u=(a[1]+b[0])*.5
        _,name,p=ray(geo,f.p(u,.511,5.637),f.p(u,.511,SKY_TOP+.05))
        assert name=="南门 · 方井之间实心吊顶框" and abs(p.z-SILL)<.001
        roof_rays.append(u)
    eval_root={r.name:_surface(r,dp)}
    open_clear=0
    for u in (23.91,24.46,24.93):
        for z in (1.344,2.114,3.017,4.222,5.781):
            aa,bb=f.p(u,.214,z),f.p(u,WELL_BACK+.098,z)
            assert not ray(eval_root,aa,bb)[1]
            # Root remains opaque behind the explicitly shallow visual recess.
            assert ray(eval_root,bb,f.p(u,WELL_BACK-.128,z))[1]==r.name
            if z<3.061:
                assert not ray(geo,aa,bb)[1],(u,z,ray(geo,aa,bb)[1])
                open_clear+=1
    for u in (A-2.6,B+2.83):
        assert ray(eval_root,f.p(u,.52,3.32),f.p(u,-.11,3.32))[1]==r.name
    assert any(o.name.startswith("南门 · 左双扇玻璃门") for o in c.objects)
    assert any(o.name.startswith("南门 · 右双扇玻璃门 · 活叶") for o in c.objects)
    glass_probe=0
    for u in (20.14,21.10,25.88):
        for z in (2.022,4.28):
            _,name,p=ray(geo,f.p(u,.478,z),f.p(u,-1.11,z))
            assert name.startswith(("南门 · 左双扇玻璃门","南门 · 暖绿灰高透幕墙板")),(u,z,name)
            assert p is not None and (p-f.a).dot(f.n)<-.67
            glass_probe+=1
    floor_hits=0
    ground=scene.objects.get("OSM 校园地表")
    if ground:
        t=_surface(ground,dp)
        for u in (A+.4,(A+B)*.5,B-.41):
            p=t.ray_cast(f.p(u,STAIR_FRONT+.06,.51),(0,0,-1),.68)[0]
            if p:
                assert LOW<p.z<.095,(u,p)
                floor_hits+=1
    return dict(editable_meshes=len(geo),south_width_m=round(f.w,3),low_axis_bays=len(XBAYS),
                raw_footprint_points=len(r.data.vertices)//2,old_low_only_boxes=655,
                six_risers=N,stair_surface_rays=stairs,handrail_feet=feet,
                guarded_near_ground_windows=windows,real_soffit_wells=len(WELLS),soffit_rays=len(roof_rays),
                shallow_open_door_clear_rays=open_clear,glass_depth_rays=glass_probe,base_ground_samples=floor_hits,local_pad_contacts=pad_contacts)


def sample(profiles,fs):
    readings={}
    for i,f in enumerate(fs):
        zz=(6.74,7.33,10.34,15.32,21.22,29.21,37.22,44.33) if i==1 else (
            .76,1.97,3.00,4.11,5.95,6.75,10.57,21.22,34.87,44.33)
        for p in (.12,.265,.39,.51,.63,.75,.904):
            for z in zz:
                d,tag,_=ray(profiles,f.p(f.w*p,2.01,z),f.p(f.w*p,-.077,z))
                readings[(i,p,z)]=(round(d,5) if d is not None else None,tag)
    return readings


def baseline_v51(scene,data):
    _,fs=frame(data)
    root=root_of(scene)
    old={o.name:o for o in (root,*root.children)}
    v=scene.view_layers[0];v.update();dp=v.depsgraph
    baseline={o.name:core_signature(o) for o in old.values()}
    old_polys={o.name:baked_polys(o,dp) for o in old.values()}
    prior=sample(volumes(old.values(),dp),fs)
    old_archives={o.get("档案编号") for o in scene.objects if o.get("档案编号")}
    c=apply_dorm18_south(scene,None,data)
    v.update()
    out=check_dorm18_south(scene,data)
    assert baseline=={o.name:core_signature(o) for o in old.values()}
    post=sample(volumes((root,*root.children),dp),fs)
    diffs={str(k):(prior[k],post[k]) for k in prior if prior[k]!=post[k]}
    assert not diffs,diffs
    assert old_archives=={o.get("档案编号") for o in scene.objects if o.get("档案编号")}
    changes=[(o,m) for o in old.values() for m in o.modifiers if m.name in {MASK,CUT_MOD,CUT_COLS_MOD}]
    try:
        for o,m in changes:m.show_viewport=False
        for o in c.objects:o.hide_viewport=True
        v.update()
        assert old_polys=={o.name:baked_polys(o,dp) for o in old.values()}
    finally:
        for o,m in changes:m.show_viewport=True
        for o in c.objects:o.hide_viewport=False
        v.update()
    out.update(unchanged_upper_or_other_face_observations=len(prior),original_b013_objects_unchanged=len(old),
               unchanged_campus_archive_ids=len(old_archives),clean_reversibility=True)
    return out


if __name__=="__main__":
    argv=sys.argv[sys.argv.index("--")+1:]
    assert len(argv) in (1,2) and (len(argv)==1 or argv[1]=="--baseline")
    fn=baseline_v51 if len(argv)==2 else check_dorm18_south
    print("DORM18_SOUTH_READBACK",json.dumps(fn(bpy.context.scene,read_layers(argv[0])),ensure_ascii=False))
