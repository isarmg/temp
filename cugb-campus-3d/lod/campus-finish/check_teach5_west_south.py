"""Reopen and validate B006 south wing western facade with actual scene rays."""
from pathlib import Path
import sys, json, gzip
import bpy
from mathutils import Vector

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
if __name__=="__main__" and "--" in sys.argv:
    lod=Path(sys.argv[sys.argv.index("--")+1]).resolve().parent.parent
    sys.path[:0]=[str(lod/"campus-finish"),str(lod),str(lod.parent)]
from refine_teach5_west_south import (AXES,WINDOWS_Z,W,H,D0,D1,X0,X1,Z0,Z1,
  OLD,COL,MARK,MASK,LEGACY_MASK,legacy_plan,get_context,assert_old_bounds,coords)


def check_teach5_west_south(scene,data,expected_scenes=22):
    bpy.context.window.scene=scene
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    root,old,origin,u,v=get_context(scene,data)
    assert_old_bounds(old,origin,u,v)
    mod=old.modifiers[MASK]
    assert mod.type=="MASK" and mod.show_viewport and mod.show_render and mod.invert_vertex_group
    assert not old.evaluated_get(dg).data.vertices and len(old.data.vertices)==8
    assert len(old.data.polygons)==6 and not old.hide_render and not old.hide_viewport
    group=old.vertex_groups[MASK]
    assert all(any(g.group==group.index and g.weight==1 for g in p.groups) for p in old.data.vertices)
    legacy,matches=legacy_plan(scene,origin,u,v)
    old_mask=legacy.modifiers[LEGACY_MASK]
    vg=legacy.vertex_groups[LEGACY_MASK]
    affected=set().union(*matches)
    assert old_mask.type=="MASK" and old_mask.show_viewport and old_mask.show_render and old_mask.invert_vertex_group
    assert {p.index for p in legacy.data.vertices if any(g.group==vg.index and g.weight==1. for g in p.groups)}==affected
    from collections import Counter
    def faces(mesh,omit=frozenset()):
        return Counter(tuple(sorted(tuple(round(n,5) for n in mesh.vertices[j].co) for j in p.vertices))
                       for p in mesh.polygons if not (set(p.vertices)&omit))
    # The two west end wings now have independent, disjoint masks.
    combined=set(affected)
    north_label="西北端翼 · 通用窗片局部遮罩"
    if legacy.modifiers.get(north_label):
        north=legacy.vertex_groups[north_label]
        north_affected={p.index for p in legacy.data.vertices if any(g.group==north.index and g.weight==1. for g in p.groups)}
        assert not combined & north_affected and len(north_affected)==80
        combined |= north_affected
    central_label="西中央 · 通用窗片局部遮罩"
    if legacy.modifiers.get(central_label):
        central=legacy.vertex_groups[central_label]
        central_affected={p.index for p in legacy.data.vertices if any(g.group==central.index and g.weight==1. for g in p.groups)}
        assert not combined & central_affected and len(central_affected)==260
        combined |= central_affected
    evaluated=legacy.evaluated_get(dg).data
    assert faces(evaluated)==faces(legacy.data,combined)
    assert len(legacy.data.polygons)-len(evaluated.polygons)==len(combined)//4
    col=bpy.data.collections[COL]; objs=set(col.objects)
    assert len(objs)==scene[MARK]["网格数"] and scene[MARK]["窗数"]==8
    assert objs=={o for o in scene.objects if o.get(MARK)}
    assert all(o.type=="MESH" and o.parent==root and o.visible_get() and not o.hide_render
               and not o.library and not o.data.library and not o.animation_data for o in objs)
    for o in objs:
        assert not o.data.validate(verbose=False)
        for q in o.data.vertices:
            x,d,z=coords(o.matrix_world@q.co,origin,u,v)
            assert X0-1e-4 <= x <= X1+1e-4 and D0-.0661 <= d <= D1+.0001 and Z0-.0001 <= z <= Z1+.0001, (o.name,x,d,z)
    # Explicit ray through each pane inside each real masonry aperture,
    # adjacent window frame, stone below/around, red skirt, shoulder.
    tag="教5西南端翼 · "
    def see(x,z,label,depth,tol=.001,prefix=tag):
        start=origin+u*x+v*(D0-.26)+Vector((0,0,z))
        h,p,normal,_,ob,_ = scene.ray_cast(dg,start,v,distance=.70)
        assert h and ob.name.startswith(prefix+label),(x,z,label,ob.name if h else None)
        assert normal.dot(-v)>.8, (label,normal.dot(-v))
        actual=coords(p,origin,u,v)[1]-D0
        assert abs(actual-depth)<tol,(label,x,z,actual,depth)
    glass=frames=skirts=walls=0
    for row,z in enumerate(WINDOWS_Z):
        for i,x in enumerate(AXES):
            key=f"第{row+1}排第{i+1}轴 · "
            for dx in (-.25,.25):
                for dy in (.60,H*.87):
                    see(x+dx,z+dy,key+"窗玻璃",.178)
                    glass+=1
            see(x,z+.60,key+"竖框2",.110)
            see(x+.24,z+H*.75,key+"横框2",.110)
            frames+=2
            see(x,z-.7,key+"红棕窗裙",-.044)
            skirts+=1
        for a,b in zip(sorted(AXES),sorted(AXES)[1:]):
            see((a+b)/2,z+.6,"窗间实墙",0.)
            walls+=1
        for x in (X0+.5,X1-.5):
            see(x,z+.6,"窗间实墙",0.)
            walls+=1
    # This blank lower third deliberately remains intact, not filled with
    # guessed openings behind trees.
    verified_lower=bpy.data.collections.get("B006 · 教5楼 | 西南端翼第三排可辨窗")
    new_frame=0
    for x in AXES:
        for z in (5.8,9.9,11.0):
            if verified_lower and x==AXES[2] and z==9.9:
                see(x,z,"竖框2",.110,prefix="教5西南三排 · ")
                new_frame+=1
            else:
                if verified_lower:
                    from refine_teach5_south_lower_2027 import A,B,Z
                    label="下实墙" if z<Z else "上实墙" if z>Z+H else "左实墙" if x<A else "右实墙"
                    see(x,z,label,0.,prefix="教5西南三排 · ")
                else:
                    see(x,z,"保留原墙轮廓",0.)
                walls+=1
    assert len(bpy.data.scenes)==expected_scenes
    if verified_lower:assert new_frame==1
    return {"新增网格":len(objs),"旧占位保留顶点":len(old.data.vertices),
            "原示意窗片局部遮罩":20,"实际窗":8,"玻璃射线":glass,"框射线":frames,"窗裙射线":skirts,
            "实墙射线":walls,"第三排实证替代旧墙框探针":new_frame,"场景":len(bpy.data.scenes)}


if __name__=="__main__":
    p=Path(sys.argv[sys.argv.index("--")+1])
    with gzip.open(p,"rt") as fp:data=json.load(fp)
    scene,=[s for s in bpy.data.scenes if any(o.get("档案编号")=="B006" for o in s.objects)]
    print("REOPEN_TEACH5_WEST_SOUTH",check_teach5_west_south(scene,data))
