"""Reopen QA for the B021 east façade. No saved changes to the supplied Blender file."""
from collections import Counter
from math import hypot, isclose
from pathlib import Path
import json
import sys

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_dorm17_east import (
    BASE_FLOOR, BASE_GLAZING, BAYS, FLOOR_STEP, LOW, MARK, MASK, PLAQUE_H,
    PLAQUE_U, PLAQUE_W, PLAQUE_Z, ROOF, ROWS, SCOPE, TITLE_CN, TITLE_NUM, VG,
    apply_dorm17_east, east_placeholder_faces, frame, placeholder, read_layers, root_of,
)
from check_teaching_lane import core_signature


def evaluated_faces(o,dp):
    ev=o.evaluated_get(dp)
    return Counter(tuple(sorted(tuple(round(v,5) for v in ev.data.vertices[i].co)
                                for i in p.vertices)) for p in ev.data.polygons)


def _quad_signature(o,i):
    poly=o.data.polygons[i]
    return tuple(sorted(tuple(round(v,5) for v in o.data.vertices[j].co) for j in poly.vertices))


def _bvh(o,dp):
    ev=o.evaluated_get(dp)
    if ev.type!="MESH" or not ev.data.polygons:
        return None
    return BVHTree.FromPolygons([ev.matrix_world@v.co for v in ev.data.vertices],
                                [tuple(p.vertices) for p in ev.data.polygons])


def _ray(bvhs,f,u,z,start=1.35,end=-.012):
    a,b=f.p(u,start,z),f.p(u,end,z)
    axis=(b-a).normalized()
    hits=[]
    for name,vol in bvhs.items():
        loc,_,_,t=vol.ray_cast(a,axis,(b-a).length)
        if loc is not None:
            hits.append((t,name))
    if not hits:return ("",None)
    t,name=min(hits)
    return name,start-t


def _bvh_set(items,dp):
    vols={o.name:_bvh(o,dp) for o in items}
    return {k:v for k,v in vols.items() if v is not None}


def _group_counts(old):
    vs={g.index:set() for g in old.vertex_groups}
    for v in old.data.vertices:
        for member in v.groups:
            vs[member.group].add(v.index)
    return {g.name:vs[g.index] for g in old.vertex_groups}


def _placeholder_partition(o, fs):
    """Classify untouched source quads by footprint edge; never infer from modifier count."""
    pts = [o.matrix_world @ x.co for x in o.data.vertices]
    bins = {i: {} for i in range(len(fs))}
    owned = set()
    for face in o.data.polygons:
        v = tuple(face.vertices)
        assert len(v) == 4 and not owned.intersection(v), ("bad source quad", face.index)
        owned.update(v)
        c = sum((pts[k] for k in v), Vector()) * .25

        def distance(i):
            f = fs[i]
            u = min(f.w, max(0., (c-f.a).dot(f.v)))
            p = f.p(u, 0., 0.)
            return hypot(c.x-p.x, c.y-p.y)

        bins[min(range(len(fs)), key=distance)][face.index] = v
    return bins


def _check_placeholder_masks(o, fs, east):
    bins = _placeholder_partition(o, fs)
    assert bins[4] == east, "east source-face classifier mismatch"
    directions = {"西南旧版": {5, 6, 7, 8, 9, 10}, "北墙": {11}, "东墙": {4}}
    ne = bpy.data.collections.get("21e · 学17楼 · 东北折面与格栅")
    if ne is not None:
        directions["东北"] = {0, 1, 2, 3}
        assert ne["替换粗门窗面"] == 28 == sum(len(bins[i]) for i in directions["东北"])

    want = {}
    for label, sides in directions.items():
        quads = {j: v for i in sides for j, v in bins[i].items()}
        assert quads, label
        want[label] = (quads, frozenset(k for v in quads.values() for k in v))

    groups = _group_counts(o)
    mod_targets = {}
    # No stray, duplicated, overlapped, filtered-out, or partially shaped masks.
    for mod in o.modifiers:
        assert mod.type == "MASK" and mod.vertex_group not in mod_targets, mod.name
        assert mod.show_viewport and mod.show_render and mod.invert_vertex_group and not mod.use_smooth, mod.name
        assert mod.vertex_group in groups, mod.vertex_group
        members = frozenset(groups[mod.vertex_group])
        targets = [label for label, (_, verts) in want.items() if members == verts]
        assert len(targets) == 1, (mod.name, mod.vertex_group, len(members))
        label = targets[0]
        assert label not in mod_targets.values(), label
        assert (mod.name == MASK) == (mod.vertex_group == VG) == (label == "东墙"), mod.name
        mod_targets[mod.vertex_group] = label
    assert set(mod_targets.values()) == set(want), mod_targets
    # Rebuild the exact masked/unmasked source-quad signatures from the allowed
    # disjoint footprints, independent of modifier names or the order of assembly.
    removed = set()
    for quads, _ in want.values():
        assert not removed.intersection(quads), "overlapping footprint masks"
        removed.update(quads)
    kept_sig = Counter(_quad_signature(o, p.index) for p in o.data.polygons if p.index not in removed)
    return kept_sig, {label: len(quads) for label, (quads, _) in want.items()}


def check_dorm17_east(scene,layers):
    f,fs=frame(layers)
    root=root_of(scene)
    assert root["高度 m"]==ROOF and len(root.data.vertices)==24
    c=bpy.data.collections[SCOPE]
    source_windows=placeholder(root)
    e_selected=east_placeholder_faces(source_windows,fs)
    assert len(e_selected)==140==c["东墙占位遮罩窗面"]
    wanted_kept, mask_counts = _check_placeholder_masks(source_windows, fs, e_selected)
    mod=source_windows.modifiers[MASK]
    v=scene.view_layers[0]
    v.update()
    dp=v.depsgraph
    new_faces=evaluated_faces(source_windows,dp)
    assert new_faces == wanted_kept, "wrong whole-scene kept placeholder faces"
    try:
        mod.show_viewport=False
        v.update()
        unmasked=evaluated_faces(source_windows,dp)
        wanted=Counter(_quad_signature(source_windows,i) for i in e_selected)
        assert not new_faces-unmasked and unmasked-new_faces==wanted
    finally:
        mod.show_viewport=True
        v.update()
    assert evaluated_faces(source_windows,dp)==new_faces
    assert len(c.objects)==50 and not c.children
    limits=[]
    for o in c.objects:
        assert o.type=="MESH" and o.parent==root and o.get(MARK) and not o.library and not o.data.library
        assert len(o.data.materials)==1 and not o.hide_render and not o.hide_viewport and not o.modifiers
        # No road/outdoor assets and no crossing to the eleven unmodified footprint sides.
        assert "门" not in o.name and len(o.data.polygons)>=6
        for p in (o.matrix_world@vert.co for vert in o.data.vertices):
            u,d = (p-f.a).dot(f.v),(p-f.a).dot(f.n)
            assert -.003<u<f.w+.003 and -.047<d<1.068 and LOW-.001<p.z<ROOF
            limits.append((u,d,p.z))
    vols=_bvh_set(c.objects,dp)
    hits=Counter()
    for row in (0,5,10,13):
        z=BASE_FLOOR+row*FLOOR_STEP
        for j,(a,b) in enumerate(BAYS):
            front_left=a+(.04 if j==0 else .50)+.11
            w=b-.097-front_left
            u=front_left+w*.17
            tag,front=_ray(vols,f,u,z+1.924)
            assert tag.startswith("东 · "+("南端窄封窗" if j==0 else "大窗左组")),(row,j,tag)
            hits["见光封窗"]+=1
            for k in range(4):
                tag,d=_ray(vols,f,a+(b-a)*.61,z+.32+k*.171)
                assert tag=="东 · 阳台连续四道赭横肋" and d>.9,(row,j,k,tag,d)
                hits["连续横肋"]+=1
            if j:
                test_u=(BAYS[j-1][1]+a)*.50+.13
                tag,back=_ray(vols,f,test_u,z+1.81)
                assert tag.startswith("东 · 退槽内侧蓝灰窄窗") and front-back>.54,(tag,front,back)
                hits["错列深差"]+=1
                tag,d=_ray(vols,f,front_left+w*.51,z+1.924)
                assert tag.startswith("东 · 窗间整高深灰百叶") and d>.85
                hits["设备百叶"]+=1
    for a,b in BASE_GLAZING:
        t,d=_ray(vols,f,a+(b-a)*.27,2.25)
        assert t.startswith("东 · 首层窄高玻璃"),(a,b,t)
        t,d=_ray(vols,f,(a+b)*.5,.62)
        assert t=="东 · 首层暖赭下嵌板",(a,b,t)
        hits["首层完整窗/窗裙"]+=1
    for u in (.25,3.11,19.8,28.6,39.8):
        assert _ray(vols,f,u,.136)[0]=="东 · 深石勒脚"
        hits["接地勒脚"]+=1
    for u in (2.17,3.13,4.57):
        assert _ray(vols,f,u,23.20)[0]=="东 · 砂赭整墙"
        hits["南端实墙"]+=1
    cn,num=(c.objects[n] for n in (TITLE_CN,TITLE_NUM))
    assert (cn.get("文字"),num.get("文字"))==("学17楼","17")
    def limits_x(o):
        u=[(o.matrix_world@v.co-f.a).dot(f.v) for v in o.data.vertices]
        return min(u),max(u)
    cn0,cn1=limits_x(cn)
    num0,num1=limits_x(num)
    assert PLAQUE_U-PLAQUE_W*.5<cn0<cn1<num0<num1<PLAQUE_U+PLAQUE_W*.5
    a=PLAQUE_U-PLAQUE_W*.5+.019+.981
    z=PLAQUE_Z-.168
    for u,vv in ((.48,.45),(1.52,.9),(1.59,.52)):
        hit=_ray(vols,f,a+u*.228,z+vv*.351)
        assert hit[0]==TITLE_NUM,hit
        hits["朝东数字笔划"]+=1
    assert _ray(vols,f,PLAQUE_U-.63,PLAQUE_Z+.13)[0]=="东楼牌 · 蓝底右弧角"
    assert _ray(vols,f,PLAQUE_U+.66,PLAQUE_Z+.190)[0]=="东楼牌 · 白底长片"
    assert min(z for u,d,z in limits)<LOW+.001
    assert max(z for u,d,z in limits)<ROOF
    return {"east_wall_m":round(f.w,3),"editable_meshes":len(vols),"balcony_bays":len(BAYS),"balcony_rows":ROWS,
            "east_only_old_quads":len(e_selected),"classified_placeholder_masks":mask_counts,"rays":dict(hits),"two_editable_sign_runs":True}


def side_points(vols,fs):
    hits={}
    for i,f in enumerate(fs):
        if i==4:continue
        for p in (.14,.31,.52,.68,.84):
            for z in (.65,2.35,4.66,7.21,11.12,23.54,39.17,48.32):
                name,d=_ray(vols,f,p*f.w,z,start=2.8,end=-.040)
                hits[i,p,z]=(name,round(d,5) if d is not None else None)
    return hits


def original_groups(o):
    return {k:v for k,v in _group_counts(o).items() if k!=VG},tuple(
        (m.name,m.type,m.vertex_group,m.show_render,m.show_viewport,m.invert_vertex_group)
        for m in o.modifiers if m.name!=MASK and m.type=="MASK")


def baseline_regression(scene,layers):
    """Apply through the same entry point as the parent build. No full-scene save."""
    _,fs=frame(layers)
    r=root_of(scene)
    v=scene.view_layers[0]
    v.update()
    dp=v.depsgraph
    originals={o.name:core_signature(o) for o in (r,*r.children)}
    old=placeholder(r)
    old_groups=original_groups(old)
    old_face_bitmap=evaluated_faces(old,dp)
    sign_codes={o.name:core_signature(o) for o in r.children if "楼牌可编辑字形" in o.name}
    assert len(sign_codes)==2
    baselines=side_points(_bvh_set((r,*r.children),dp),fs)
    archive_ids={o.get("档案编号") for o in scene.objects if o.get("档案编号")}
    north_before=None
    if scene.objects.get("OSM 校园地表"):
        from refine_dorm17_north import check_dorm17_north
        north_before=check_dorm17_north(scene,layers)
    new=apply_dorm17_east(scene,None,layers)
    v.update()
    report=check_dorm17_east(scene,layers)
    assert originals=={o.name:core_signature(o) for o in (r,*r.children) if o.name in originals}
    assert original_groups(old)==old_groups
    assert sign_codes=={o.name:core_signature(o) for o in r.children if o.name in sign_codes}
    assert archive_ids=={o.get("档案编号") for o in scene.objects if o.get("档案编号")}
    # A new attached profile may be visible near a tiny corner; order/distance of
    # all previously present geometry on other sides nevertheless must be invariant.
    after=side_points(_bvh_set((r,*r.children),dp),fs)
    different={k:(baselines[k],after[k]) for k in baselines if baselines[k]!=after[k]}
    assert not different,different
    mod=old.modifiers[MASK]
    names=tuple(new.objects)
    try:
        mod.show_viewport=False
        for o in names:o.hide_viewport=True
        v.update()
        assert evaluated_faces(old,dp)==old_face_bitmap
        assert not any(o.visible_get(view_layer=v) for o in names)
    finally:
        mod.show_viewport=True
        for o in names:o.hide_viewport=False
        v.update()
    if north_before is not None:
        assert north_before==check_dorm17_north(scene,layers)
    report.update(old_b021_objects=len(originals),unchanged_archive_ids=len(archive_ids),
                  unchanged_other_face_rays=len(baselines),preserved_old_sign_meshes=len(sign_codes),
                  clean_reverse=True,north_regression=north_before)
    return report


if __name__=="__main__":
    a=sys.argv[sys.argv.index("--")+1:]
    assert len(a) in (1,2) and (len(a)==1 or a[1]=="--baseline")
    scene=bpy.context.scene
    layers=read_layers(a[0])
    result=baseline_regression(scene,layers) if len(a)==2 else check_dorm17_east(scene,layers)
    print("DORM17_EAST_READBACK",json.dumps(result,ensure_ascii=False))
