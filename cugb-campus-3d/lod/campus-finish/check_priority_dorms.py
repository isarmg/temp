"""Structural checks for independently editable B012, B013 and B021."""
import argparse
import gzip
import json
from pathlib import Path
import sys
import bpy
from mathutils import Vector

KEYS={"B012":"w244249222","B013":"w244249223","B021":"w299166889"}
GROUP_NAMES={
    "B012":"23 · 学19楼 · 南面凹庭公开外观",
    "B013":"22 · 学18楼 B013 · 西界外单栋例外",
    "B021":"21 · 学17楼 · 公开实景的西南外立面",
}

def check_priority_dorms(scene,scoped,full,which=tuple(KEYS)):
    active=set(which)
    scope_by_code={b["archive_code"]:b for b in scoped["buildings"] if b["campus"] or b["archive_code"]=="B023"}
    assert len(scope_by_code)==55 and "B013" not in scope_by_code
    roots=[o for o in scene.objects if o.get("档案编号") and
           not (o.get("档案编号")=="B031" and o.get("东区单栋例外")) and
           (o.get("校区边界内") or o.get("档案编号")=="B023")]
    actual={o["档案编号"]:o for o in roots}
    assert len(roots)==len(actual)==55+("B013" in active)
    assert set(actual)==set(scope_by_code)|({"B013"} if "B013" in active else set())
    assert len([s for s in bpy.data.scenes if s!=scene])==21
    assert not bpy.data.actions and not bpy.data.libraries
    required={"EastCampusPlacardsSans.otf","EastCampusPlacardsSerif.otf",
              "B036DiningPlaqueSerif.otf","Teaching24SignSans.otf","Teaching24SignSerif.otf"}
    assert required.issubset(Path(f.filepath).name for f in bpy.data.fonts if f.packed_file)
    dg=scene.view_layers[0].depsgraph
    result={}
    for code in which:
        o=actual[code]
        assert o["地图ID"]==KEYS[code] and o.type=="MESH" and o.data.polygons
        group=bpy.data.collections[GROUP_NAMES[code]]
        mesh=[p for p in group.all_objects if p!=o]
        assert mesh and all(p.parent==o and p.type=="MESH" and len(p.data.polygons) and
                            not p.get("档案编号") and not p.get("地图ID") for p in mesh)
        assert min(p.matrix_world.translation.z for p in mesh)>-.10
        row={"editable_meshes":len(mesh)}
        if code=="B013":
            b,=[q for q in full["buildings"] if q["key"]==KEYS[code]]
            v2={(round(v.co.x,3),round(v.co.y,3)) for v in o.data.vertices}
            assert v2=={tuple(p) for p in b["polygon"][0]}
            assert o["东区单栋例外"] and group["西界有符号距离 m"] < -2.6
            row["signed_x_offset_m"]=group["西界有符号距离 m"]
            row["footprint_vertices"]=len(v2)
            assert {"B013 · 东墙阳台","B013 · 南墙阳台"}=={c.name for c in group.children}
        else:
            b=scope_by_code[code]
            assert abs(o["高度 m"]-b["height"])<1e-5
            v2={(round((o.matrix_world@v.co).x,3),round((o.matrix_world@v.co).y,3))
                for v in o.data.vertices}
            assert v2=={tuple(p) for p in b["polygon"][0]}
            base=next(p for p in o.children if "示意门窗" in p.name)
            mod=next(m for m in base.modifiers if m.type=="MASK")
            assert mod.invert_vertex_group
            row["masked_generic_windows"]=len(base.data.polygons)-len(base.evaluated_get(dg).data.polygons)
            expected=group["已遮挡的原示意窗格"]
            if (code=="B012" and o.get("东西侧架空")) or (code=="B021" and bpy.data.collections.get("21b · 学17楼 · 北长墙与西段门厅")):
                added=[m for m in base.modifiers if m!=mod and m.type=="MASK" and
                       ("不在柱间" in m.name or "隐藏新立面后的示意窗" in m.name
                        or (code=="B012" and m.name=="B012 · 外西实墙后旧示意窗遮罩"))]
                assert added and all(m.invert_vertex_group for m in added)
                indices=[base.vertex_groups[m.vertex_group].index for m in (mod,*added)]
                member=[{v.index for v in base.data.vertices
                         if any(g.group==i and g.weight>0.5 for g in v.groups)} for i in indices]
                original=sum(any(v in member[0] for v in p.vertices) for p in base.data.polygons)
                assert original==expected>0
                covered=set().union(*member)
                expected=sum(any(v in covered for v in p.vertices) for p in base.data.polygons)
                assert expected>original
            assert row["masked_generic_windows"]==expected>0
            assert row["masked_generic_windows"]<len(base.data.polygons)
        if code=="B012":
            # Behind a solid projection-backed frame is not a visible pane.
            court=next(c for c in group.children if c.name.endswith(" 7"))
            gl=next(p for p in court.objects if p.name.startswith("凹庭白框封窗 · 玻璃"))
            boxes=[gl.data.vertices[i:i+8] for i in range(0,len(gl.data.vertices),8)]
            centres=[sum((gl.matrix_world@v.co for v in vs),Vector((0,0,0)))/8 for vs in boxes]
            centres=[p for p in centres if 11<p.z<37][::2]
            assert len(centres)>=5
            for target in centres:
                hit=scene.ray_cast(dg,target+Vector((0,-.36,0)),Vector((0,1,0)),distance=.49)
                assert hit[0] and hit[4]==gl, ("white frames must not conceal recessed glazing", tuple(target))
            row["visible_enclosed_balcony_rays"]=len(centres)
        if code=="B021":
            assert any("学17楼" in p.name and "楼牌可编辑字形" in p.name for p in mesh)
            assert any("字形 · 17" in p.name for p in mesh)
        result[code]=row
    return result


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--layers",type=Path,required=True)
    p.add_argument("--full",type=Path,required=True)
    p.add_argument("--which",nargs="+",choices=KEYS,default=tuple(KEYS))
    a=p.parse_args(sys.argv[sys.argv.index("--")+1:])
    scene=next(s for s in bpy.data.scenes if s.name.startswith("主场景"))
    bpy.context.window.scene=scene
    print(json.dumps(check_priority_dorms(scene,json.load(gzip.open(a.layers,"rt")),
              json.load(gzip.open(a.full,"rt")),a.which),ensure_ascii=False))
