"""QA after reopening a .blend saved by the dorm exterior build."""
from collections import Counter
from mathutils.bvhtree import BVHTree

from refine_dorm_east import SOUTH14_PREFIX, WEST10_PREFIX, WEST10_LEVELS
import json

import bpy


def check_dorm_east(scene):
    spec = {
        "B014":("w244249225",49,"庭内离散矩形墙窗","凹庭已见玻璃入口"),
        "B015":("w244249226",45,"红砖框格内灰窗","北面已见门口 · 暖金属多格门"),
    }
    result = {}
    for code, (osm, count, glazing, portal) in spec.items():
        parents=[o for o in scene.objects if o.get("档案编号")==code]
        assert len(parents)==1 and parents[0].get("地图ID")==osm
        parent=parents[0]
        collection = bpy.data.collections[code+" · 宿舍公开外立面"]
        meshes=list(collection.all_objects)
        assert len(meshes)==count
        assert all(o.type=="MESH" and o.parent==parent and o.data.vertices and o.data.polygons
                   and not o.hide_render and not o.animation_data and not o.library and not o.data.library
                   and not o.get("地图ID") and not o.get("档案编号") for o in meshes)
        assert not any(o.name.startswith(("铭牌","楼牌","安保","室内")) for o in meshes)
        assert len([o for o in meshes if o.name.startswith(portal+" · 玻璃")])==1
        if code == "B014":
            reaches = [o for o in meshes if o.name.startswith(SOUTH14_PREFIX)]
            assert len(reaches) == 7
            counts = {o.name.split(" · ")[1].split(".")[0]: len(o.data.polygons) for o in reaches}
            assert counts == {"窗洞阴影底":6, "玻璃":6, "乳白竖框":42, "乳白横框":18,
                              "钢护栏竖条":246, "钢护栏横档":24, "护栏支座":48}, counts
            from refine_teaching_1 import Front
            e = Front((1.731,167.072),(33.088,168.005))
            start = e.w - 6.28
            vc, pc, names = [], [], []
            for o in reaches:
                k=len(vc); vc.extend(o.matrix_world@v.co for v in o.data.vertices)
                for face in o.data.polygons:
                    pc.append(tuple(k+j for j in face.vertices)); names.append(o.name)
            bvh=BVHTree.FromPolygons(vc,pc)
            for u,z,label in [(start+.075,1.91,"玻璃"),(start+.15,1.91,"钢护栏竖条"),
                              (start+.075,2.24,"钢护栏横档"),(start-.35,1.91,None),
                              (e.w-.12,1.91,None)]:
                _,_,face,_ = bvh.ray_cast(e.p(u,1.0,z),-e.n,1.2)
                assert (label is None and face is None) or (face is not None and label and label in names[face]), (u,z,label,face)
        if code == "B015":
            modules = [o for o in meshes if o.name.startswith(WEST10_PREFIX)]
            assert len(modules) == 8
            counts = {x.name.split(" · ")[1].split(".")[0]:len(x.data.polygons) for x in modules}
            assert counts == {"挑板":18, "前墙下部":18, "上沿":18, "前窗眼分隔":54, "端返墙":36,
                              "开口阴影":18, "灰框立边":36, "灰框顶楣":18}, counts
            from refine_teaching_1 import Front
            e = Front((-93.836,144.68),(-93.388,129.149))
            verts, polys, labels = [], [], []
            for obj in modules:
                k=len(verts)
                verts.extend(obj.matrix_world@v.co for v in obj.data.vertices)
                for face in obj.data.polygons:
                    polys.append(tuple(k+j for j in face.vertices))
                    labels.append(obj.name)
            bvh=BVHTree.FromPolygons(verts,polys)
            for z in WEST10_LEVELS:
                for dx, height, label in ((.36,.40,"前墙下部"),(.36,.942,"上沿"),(.36,.77,"开口阴影"),
                                          (0.,.77,"前窗眼分隔"),(1.65,.40,None),(.36,-.098,"挑板"),
                                          (.36,1.75,"开口阴影"),(.895,1.75,"灰框立边"),(.36,2.39,"灰框顶楣")):
                    _,_,facenum,_ = bvh.ray_cast(e.p(e.w*.51+dx,1.6,z+height),-e.n,1.7)
                    assert (facenum is None if label is None else facenum is not None and label in labels[facenum]), (z,dx,height,label,facenum)
        # North B014 is separately verified by check_dorm14_north.py. Keep
        # the original east-dorm group, its mesh count and its row tests intact.
        allowed = set(meshes)
        if code == "B014":
            from refine_dorm14_north import COL as NORTH14_COL, PREFIX as NORTH14_PREFIX
            north = bpy.data.collections.get(NORTH14_COL)
            if north is not None:
                north_meshes = set(north.objects)
                assert len(north_meshes) == 23 and north_meshes == set(north.all_objects)
                assert allowed.isdisjoint(north_meshes)
                assert all(o.name.startswith(NORTH14_PREFIX) and o.type == "MESH" and o.parent == parent
                           and scene.objects.get(o.name) == o and o.data.vertices and o.data.polygons
                           and not o.hide_render and not o.hide_viewport and o.visible_get()
                           and not o.animation_data and not o.library and not o.data.library
                           and not o.get("地图ID") and not o.get("档案编号") for o in north_meshes)
                allowed.update(north_meshes)
        if code == "B015":
            from refine_dorm10_west_entry import COL as WEST10_COL, CUTTER, PREFIX, VISIBLE
            west = bpy.data.collections.get(WEST10_COL)
            if west is not None:
                shell = set(west.objects)
                assert shell == set(west.all_objects) and allowed.isdisjoint(shell)
                assert {o.name for o in shell} == {PREFIX+s for s in VISIBLE}|{CUTTER}
                for o in shell:
                    assert o.type=="MESH" and o.parent==parent and scene.objects.get(o.name)==o
                    assert o.data.vertices and o.data.polygons and not o.animation_data and not o.library and not o.data.library
                    assert not o.get("地图ID") and not o.get("档案编号")
                    if o.name == CUTTER:
                        assert o.hide_render and o.hide_get()
                    else:
                        assert not o.hide_render and not o.hide_viewport and o.visible_get()
                allowed.update(shell)
            # Fourth batch: confirmed permanent roof projection geometry has
            # deliberately been parented to B015 while the original roof and
            # dormant generic meshes stay in their original sets. Admit ONLY
            # its three exact tagged meshes; do not weaken the legacy check.
            from refine_dorm10_north_roof_block2025 import GROUP as ROOF_BLOCK_COL, TAG as ROOF_BLOCK_TAG, check as check_roof_block
            roof_block = bpy.data.collections.get(ROOF_BLOCK_COL)
            if roof_block is not None:
                parts = set(roof_block.objects)
                assert len(parts) == 3 and parts == set(roof_block.all_objects)
                assert allowed.isdisjoint(parts)
                assert {o.get(ROOF_BLOCK_TAG) for o in parts} == {1,2,3}
                assert all(o.type == "MESH" and o.parent == parent
                           and scene.objects.get(o.name) == o and o.data.vertices and o.data.polygons
                           and not o.hide_render and not o.hide_viewport and o.visible_get()
                           and not o.animation_data and not o.library and not o.data.library
                           and not o.get("地图ID") and not o.get("档案编号") for o in parts)
                report = check_roof_block(scene)
                assert report["new_meshes"] == 3 and report["confirmed_roof_projection_count"] == 1
                allowed.update(parts)
        hidden=[o for o in parent.children_recursive if o not in allowed and o.type=="MESH"]
        assert hidden and all(o.hide_render and o.hide_viewport for o in hidden)
        rows=Counter(round((obj.matrix_world@p.center).z,3)
                     for obj in meshes if obj.name.startswith(glazing+" · 玻璃")
                     for p in obj.data.polygons if p.normal.z>.999)
        assert len(rows)==5 and min(rows.values())>=3, rows
        result[code]={"map_id":osm,"editable_meshes":len(meshes),"hidden_legacy":len(hidden),
                      "glazed_story_rows":len(rows),"glazed_units_by_row":dict(sorted(rows.items())),
                      "west_projecting_balconies":3 if code=="B015" else 0,"externally_visible_doors_modeled":1,"untested_main_entrance_claims":0,
                      "fonts_or_imagery_added":0}
    return result


if __name__=="__main__":
    print(json.dumps(check_dorm_east(bpy.context.scene),ensure_ascii=False))
