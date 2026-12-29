"""B006 westward northern wing: two photo-visible rows of four recessed windows.
Replaces exactly one reversible original placeholder box, not the rest of the
old geometry. Dependencies are the existing integration modules.
"""
import math
from pathlib import Path
import gzip
import json
import sys

import bpy
from mathutils import Vector
if __name__ == "__main__" and "--" in sys.argv:
    lod = Path(sys.argv[sys.argv.index("--")+1]).resolve().parent.parent
    sys.path[:0] = [str(lod/"campus-finish"), str(lod), str(lod.parent)]


from build_blender import collection
from build_east_gate import Batches
from refine_teaching_5 import MAP_ID, OUTER, INNER, REAR, FIRST, PITCH, H, frame

COL = "B006 · 教5楼 | 西北端翼窗列"
MARK = "B006西北翼实证"
OLD = "B006 · 北翼后墙示意"
MASK = "西北端翼 · 原后墙可逆隐藏"
LEGACY = "B006 · 教五楼 · w171762249 · 示意门窗"
LEGACY_MASK = "西北端翼 · 通用窗片局部遮罩"
SOURCE = "2026-12-07 校方雪景 071723283eyc.jpg；西面北翼端头，逸夫楼以南、画面左侧。"
# Model local x increases north and d east. Photo shows four upper axes
# left of mascot; retain the existing facade rhythm as approximate spacing.
AXES = (43.96, 41.45, 38.94, 36.43)
WINDOWS_Z = (FIRST + 2*PITCH, FIRST + 3*PITCH)
W = 1.43
# Same local bounds as the old rear wall box, which is 0.40 m thick.
X0, X1 = INNER, OUTER
D0, D1 = REAR+.01, REAR+.41
Z0, Z1 = 0., 18.83


def get_context(scene, data):
    root, = [o for o in scene.objects if o.get("档案编号") == "B006"]
    assert root["地图ID"] == MAP_ID and root.get("教5楼全景")
    origin, u, v = frame(data)
    old = bpy.data.objects[OLD]
    assert old.parent == root and old.type == "MESH" and len(old.data.vertices) == 8
    return root, old, origin, u, v


def coords(p, origin, u, v):
    p = p-origin
    return (p.dot(u), p.dot(v), p.z)


def assert_old_bounds(old, origin, u, v):
    pts = [coords(old.matrix_world@p.co, origin, u, v) for p in old.data.vertices]
    bounds = tuple(x for values in zip(*pts) for x in (min(values), max(values)))
    target = (X0, X1, D0, D1, Z0, Z1)
    assert all(abs(a-b)<.001 for a,b in zip(target,bounds)), (bounds, target)


def legacy_plan(scene, origin, u, v):
    obj=scene.objects[LEGACY]
    # Legacy hidden-render but viewport-visible single faces. Remove only
    # the complete old north rear-wing flat faces, including ones under the
    # newly evidenced pair of rows; other elevations untouched.
    assert obj.hide_render and len(obj.data.vertices)==1320
    matches=[]
    for p in obj.data.polygons:
        assert len(p.vertices)==4
        points=[coords(obj.matrix_world@obj.data.vertices[j].co,origin,u,v) for j in p.vertices]
        xs,ds,zs=zip(*points)
        if min(xs)>=X0-.001 and max(xs)<=X1+.001 and D0-.061<=min(ds)<=max(ds)<=D0-.037:
            matches.append(frozenset(p.vertices))
    assert len(matches)==20 and len(set().union(*matches))==80
    return obj,matches


def mask_legacy(obj,matches):
    assert not obj.modifiers.get(LEGACY_MASK)
    grp=obj.vertex_groups.new(name=LEGACY_MASK)
    grp.add(sorted(set().union(*matches)),1.,'REPLACE')
    mod=obj.modifiers.new(LEGACY_MASK,'MASK')
    mod.vertex_group=grp.name
    mod.invert_vertex_group=True
    mod.use_smooth=False


def apply_teach5_west_north(scene, data):
    root, old, origin, u, v = get_context(scene,data)
    assert_old_bounds(old,origin,u,v)
    legacy,matches=legacy_plan(scene,origin,u,v)
    assert old.modifiers.get(MASK) is None and bpy.data.collections.get(COL) is None
    assert not old.hide_render and not old.hide_viewport
    col = collection(COL, root.users_collection[0])
    col["参考"] = SOURCE
    col["精度限制"] = "仅西面北端翼上2排4轴；开间及窗尺寸估配，其余屋面、墙面和被遮部位未核。"
    g = Batches(col)
    angle = math.atan2(u.y,u.x)
    mats = {
        "stone": old.active_material,
        "red": bpy.data.materials["教5楼 · 红棕窗裙"],
        "stripe": bpy.data.materials["教5楼 · 石材收口"],
        "dark": bpy.data.materials["教5楼 · 室内与下口"],
        "frame": bpy.data.materials["教5楼 · 灰铝窗框"],
        "glass0": bpy.data.materials["教5楼 · 青灰窗 01"],
        "glass1": bpy.data.materials["教5楼 · 青灰窗 03"],
    }
    def box(name,key,a,b,c,d,lo,hi):
        assert b>a and d>c and hi>lo, (name,a,b,c,d,lo,hi)
        p = origin + u*((a+b)*.5) + v*((c+d)*.5) + Vector((0,0,(lo+hi)*.5))
        g.box("教5西北端翼 · "+name,mats[key],*p,b-a,d-c,hi-lo,angle)

    # Subdivide the one old box into contiguous stone strips and piers.
    # The unseen lower portion is replaced by geometrically identical stone,
    # not invented windows. All old non-target meshes are untouched.
    cuts = sorted([Z0,Z1] + [z+dz for z in WINDOWS_Z for dz in (0,H)])
    for lo,hi in zip(cuts,cuts[1:]):
        open_row = any(z+1e-5 < (lo+hi)/2 < z+H-1e-5 for z in WINDOWS_Z)
        if not open_row:
            box("保留原墙轮廓 · 实墙","stone",X0,X1,D0,D1,lo,hi)
            continue
        cursor = X0
        for x in sorted(AXES):
            a,b=x-W/2,x+W/2
            box("窗间实墙","stone",cursor,a,D0,D1,lo,hi)
            cursor=b
        box("窗间实墙","stone",cursor,X1,D0,D1,lo,hi)

    # Dark backing lies at the back of the unchanged old wall thickness,
    # while glass and frame are correctly recessed from the outer stone edge.
    # Do not duplicate or guess air-conditioning clusters or obscured windows.
    for row,z in enumerate(WINDOWS_Z):
        for i,x in enumerate(AXES):
            a,b=x-W/2,x+W/2
            tag=f"第{row+1}排第{i+1}轴 · "
            box(tag+"后衬","dark",a,b,D0+.335,D0+.390,z,z+H)
            box(tag+"窗台","stripe",a-.035,b+.035,D0-.065,D0+.270,z-.065,z)
            # stone jambs and lintel: small, closed, non-overlapping volumes.
            box(tag+"左石返","stone",a,a+.055,D0,D0+.285,z,z+H)
            box(tag+"右石返","stone",b-.055,b,D0,D0+.285,z,z+H)
            box(tag+"上石返","stone",a+.055,b-.055,D0,D0+.285,z+H-.055,z+H)
            # Fill each pane separately with narrow silver gray framing.
            ia,ib=a+.055,b-.055
            fw=.060; frame_front=D0+.110; frame_back=D0+.174
            for j,xx in enumerate((ia+fw/2,x,ib-fw/2)):
                box(tag+f"竖框{j+1}","frame",xx-fw/2,xx+fw/2,
                    frame_front,frame_back,z,z+H-.055)
            for j,(zl,zh) in enumerate(((z,z+.055),(z+H*.75-.025,z+H*.75+.025),(z+H-.11,z+H-.055))):
                for a2,b2 in ((ia+fw,x-fw/2),(x+fw/2,ib-fw)):
                    box(tag+f"横框{j+1}","frame",a2,b2,frame_front,frame_back,zl,zh)
            for key,(a2,b2) in zip(("glass0","glass1"),((ia+fw,x-fw/2),(x+fw/2,ib-fw))):
                for zl,zh in ((z+.055,z+H*.75-.025),(z+H*.75+.025,z+H-.110)):
                    box(tag+"窗玻璃",key,a2,b2,D0+.178,D0+.203,zl,zh)
            # The photo shows the reddish apron between visible upper rows;
            # just below their tops, a small pale square appears on each
            # clearly visible column on the original, except appliances hide
            # some squares. Keep color panels, omit specific ornament where
            # its shape is blocked by appliances/twigs.
            bottom=z-1.34; top=z-.08
            box(tag+"红棕窗裙","red",a-.025,b+.025,D0-.044,D0,bottom,top)

    objects = g.flush()
    for ob in objects:
        ob.data.transform(root.matrix_world.inverted())
        ob.parent = root
        ob[MARK] = True
        ob["参考"] = SOURCE
        ob["估测尺寸"] = True

    # Old object is retained, including all original vertices, with an
    # explicitly named reversible mask (not hide_render, to preserve legacy QA).
    grp=old.vertex_groups.new(name=MASK)
    grp.add(list(range(len(old.data.vertices))),1.,'REPLACE')
    mod=old.modifiers.new(MASK,'MASK')
    mod.vertex_group=grp.name
    mod.invert_vertex_group=True
    mod.use_smooth=False
    mask_legacy(legacy,matches)
    scene[MARK]={"网格数":len(objects),"窗轴数":4,"窗排数":2,"窗数":8,"旧示意片遮罩":20}
    bpy.context.view_layer.update()
    return len(objects)

def check_teach5_west_north(scene,data):
    from collections import Counter
    bpy.context.window.scene=scene
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    root,old,origin,u,v=get_context(scene,data)
    assert_old_bounds(old,origin,u,v)
    mod=old.modifiers[MASK]
    assert mod.type=="MASK" and mod.show_viewport and mod.show_render and mod.invert_vertex_group
    assert len(old.data.vertices)==8 and len(old.evaluated_get(dg).data.vertices)==0
    legacy,matches=legacy_plan(scene,origin,u,v)
    mask=legacy.modifiers[LEGACY_MASK];group=legacy.vertex_groups[LEGACY_MASK]
    affected=set().union(*matches)
    assert mask.type=="MASK" and mask.invert_vertex_group
    assert {p.index for p in legacy.data.vertices if any(g.group==group.index and g.weight==1. for g in p.groups)}==affected
    from refine_teach5_west_south import LEGACY_MASK as SOUTH_MASK
    if legacy.modifiers.get(SOUTH_MASK):
        sg=legacy.vertex_groups[SOUTH_MASK]
        other={p.index for p in legacy.data.vertices if any(g.group==sg.index and g.weight==1. for g in p.groups)}
        assert not affected & other
        affected |= other
    central_label="西中央 · 通用窗片局部遮罩"
    if legacy.modifiers.get(central_label):
        gp=legacy.vertex_groups[central_label]
        central_affected={p.index for p in legacy.data.vertices if any(g.group==gp.index and g.weight==1. for g in p.groups)}
        assert not affected & central_affected and len(central_affected)==260
        affected |= central_affected
    def faces(mesh,omit=frozenset()):
        return Counter(tuple(sorted(tuple(round(n,5) for n in mesh.vertices[j].co) for j in p.vertices))
                       for p in mesh.polygons if not (set(p.vertices)&omit))
    assert faces(legacy.evaluated_get(dg).data)==faces(legacy.data,affected)
    col=bpy.data.collections[COL]
    assert len(col.objects)==scene[MARK]["网格数"] and scene[MARK]["窗数"]==8
    assert all(o.type=="MESH" and o.parent==root and o.get(MARK) for o in col.objects)
    tag="教5西北端翼 · "
    def see(x,z,label,depth,tol=.001):
        start=origin+u*x+v*(D0-.26)+Vector((0,0,z))
        hit,p,normal,_,ob,_=scene.ray_cast(dg,start,v,distance=.70)
        assert hit and ob.name.startswith(tag+label),(x,z,label,ob.name if hit else None)
        assert normal.dot(-v)>.8
        assert abs(coords(p,origin,u,v)[1]-D0-depth)<tol
    glass=walls=0
    for row,z in enumerate(WINDOWS_Z):
        for i,x in enumerate(AXES):
            key=f"第{row+1}排第{i+1}轴 · "
            for dx in (-.25,.25):
                for dz in (.60,H*.87):
                    see(x+dx,z+dz,key+"窗玻璃",.178);glass+=1
        for x in (X0+.5,X1-.5):
            see(x,z+.60,"窗间实墙",0.);walls+=1
    for x in AXES:
        see(x,9.9,"保留原墙轮廓",0.);walls+=1
    return {"新增网格":len(col.objects),"实际窗":8,"玻璃射线":glass,"保留实墙射线":walls,"原示意片北侧遮罩":20}
