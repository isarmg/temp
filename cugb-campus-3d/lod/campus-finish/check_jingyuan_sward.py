"""Blender reload: turf ground, benchmark clearances, retained hedges, real instances."""
from collections import Counter
import math, bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_jingyuan_sward import GROUP,LIB,OLD,MASK,Z,_ring,_roots
from refine_dongxu_sward import signed_clearance
from refine_diagonal_grove import FLOOR,UP
from check_diagonal_grove import to_axis,_bvh

def check_jingyuan_sward(scene,data=None):
    g=bpy.data.collections[GROUP];lib=bpy.data.collections[LIB]
    assert len(g.objects)==7 and len(lib.objects)==4
    bed=scene.objects[FLOOR];ring=_ring(scene)
    turf=_bvh([bed])
    v=scene.view_layers[0];v.update()
    hedge=scene.objects[OLD]
    flags=hedge.data.attributes[MASK].data
    count=0
    for pt,k in zip(hedge.data.vertices,flags):
        p=hedge.matrix_world@pt.co
        assert k.value==(signed_clearance(p.x,p.y,ring)<0)
        count+=int(k.value)
    assert count==g['保留园外原绿篱'] and len(flags)-count==41
    sprays={o.name:o for o in g.objects if o.modifiers}
    from jingyuan_bamboo_walk import GROUP as WALK, MASK as WALK_MASK, covered, SHIFT, SOIL, NAMES
    has_walk=WALK in bpy.data.collections
    visible_counts={}
    from refine_jingyuan_south_paths_2027 import COL as SOUTH, MASK as SOUTH_MASK, covered as south_covered
    has_south=SOUTH in bpy.data.collections
    expected_grass_centers=Counter()
    visible_grass_centers=Counter()
    for name,o in sprays.items():
        if has_walk and "短草" in name:
            grass_flags=o.data.attributes[WALK_MASK].data
            south_flags=o.data.attributes[SOUTH_MASK].data if has_south else None
            if has_south:assert len(south_flags)==len(grass_flags)
            for vertex,k in zip(o.data.vertices,grass_flags):
                p=o.matrix_world@vertex.co
                assert k.value==(not covered(p.x,p.y))
                if has_south:assert south_flags[vertex.index].value==(not south_covered(p.x,p.y))
                if k.value and (not has_south or south_flags[vertex.index].value):expected_grass_centers[(name,tuple(round(x,5) for x in p))]+=1
            visible_counts[name]=sum(k.value and (not has_south or south_flags[i].value) for i,k in enumerate(grass_flags))
        else:visible_counts[name]=len(o.data.vertices)
    bamboo=[o for o in g.objects if not o.modifiers]
    assert len(sprays)==4 and len(bamboo)==3
    assert all(not o.hide_render and not o.hide_get(view_layer=v) for o in g.objects)
    pts={o.name:max(p.co.xy.length for p in o.data.vertices) for o in lib.objects}
    radius={o.name:max(p.co.length for p in o.data.vertices) for o in lib.objects}
    ctr=Counter()
    hedge_centers=Counter()
    gap=100.;clear=1000.;n=0;cells=set()
    roots=_roots(scene)
    for inst in v.depsgraph.object_instances:
        if not inst.is_instance or not inst.parent:continue
        name=inst.parent.original.name
        if name==OLD:
            ctr[OLD]+=1
            hedge_centers[tuple(round(x,5) for x in inst.matrix_world.translation)]+=1
        elif name in sprays:
            ctr[name]+=1
            m=inst.matrix_world
            p=m.translation
            grass="短草" in name
            rr=(pts if grass else radius)[inst.object.original.name]*max(m.to_scale())
            clear=min(clear,to_axis(p)-rr)
            if grass:
                if has_walk:visible_grass_centers[(name,tuple(round(x,5) for x in p))]+=1
                d=signed_clearance(p.x,p.y,ring)-rr
                gap=min(gap,d)
                assert abs(p.z-Z)<1e-5 and d>.11
                assert abs(p.x-405)>1.03 or abs(p.y-68.70)>.57
                assert all(math.hypot(p.x-x,p.y-y)>r+.109 for x,y,r in roots)
                if n%17==0:
                    hit=turf.ray_cast(p+UP*.115,-UP,.24)[0]
                    assert hit and abs(hit.z-Z)<1e-5
                n+=1;cells.add((int(p.x),int(p.y)))
    # Leiyuan replaces only its separately evidenced nine schematic hedge balls.
    # Preserve the original Jingyuan mask and independently verify all remaining
    # source anchors, not merely a relaxed total count.
    from leiyuan_north_walk import GROUP as LEIYUAN, MASK as LEIYUAN_MASK
    extra=set(LEIYUAN_MASK) if LEIYUAN in scene.collection.children else set()
    if extra:
        assert set(hedge.get("磊园北口遮罩原点号",[]))==extra and all(flags[i].value for i in extra)
    from refine_senyuan_entry import COL as SENYUAN, MASK as SENYUAN_MASK, ATTR as SENYUAN_ATTR, TAG as SENYUAN_TAG
    senyuan_extra=set(SENYUAN_MASK) if SENYUAN in scene.collection.children else set()
    if senyuan_extra:
        assert set(hedge.get(SENYUAN_TAG,[]))==senyuan_extra
        assert not senyuan_extra&extra and all(flags[i].value for i in senyuan_extra)
        senyuan_flags=hedge.data.attributes[SENYUAN_ATTR].data
        assert len(senyuan_flags)==len(flags)
        assert all(k.value==(i not in senyuan_extra) for i,k in enumerate(senyuan_flags))
    excluded=extra|senyuan_extra
    want_centers=Counter(tuple(round(x,5) for x in hedge.matrix_world@pt.co) for pt,k in zip(hedge.data.vertices,flags) if k.value and pt.index not in excluded)
    assert ctr.pop(OLD)==count-len(excluded) and hedge_centers==want_centers
    assert ctr==Counter(visible_counts)
    if has_walk:assert visible_grass_centers==expected_grass_centers
    assert g["短草簇"]==sum(len(o.data.vertices) for k,o in sprays.items() if "短草" in k)
    assert n==sum(v for k,v in visible_counts.items() if "短草" in k) and n>6000 and len(cells)>450
    stalks=scene.objects["晶园 · 分节细竹秆"]
    bamboo_ground=_bvh([scene.objects[NAMES["soil"]]]) if has_walk else turf
    tested=0
    for j in range(0,len(stalks.data.vertices),14):
        p=sum((v.co for v in stalks.data.vertices[j:j+7]),Vector())/7
        if p.z>.024:continue
        q=stalks.matrix_world@p
        hit=bamboo_ground.ray_cast(q+.15*UP,-UP,.25)[0]
        assert hit and hit.z>q.z and signed_clearance(p.x,p.y,ring)>.96
        if has_walk:assert (q-p-SHIFT).length<.0001 and signed_clearance(q.x,q.y,SOIL)>.10
        tested+=1
    assert tested==g['竹秆']
    for o in bamboo:
        for v in o.data.vertices:clear=min(clear,to_axis(o.matrix_world@v.co))
    assert clear>4.2,clear
    return dict(retained_hedges=count-len(excluded),leiyuan_separate_replacements=len(extra),senyuan_separate_replacements=len(senyuan_extra),replaced_interior_hedges=41,grass_clumps=n,
                blades=n*g["单簇叶数"],covered_m2_cells=len(cells),supported_bamboo=tested,
                bamboo_sprays=sum(ctr.values())-n,grass_edge_gap_m=round(gap,3),
                nearest_axis_clearance_bound_m=round(clear,3),physical_turf_rays=(n+16)//17+tested)
