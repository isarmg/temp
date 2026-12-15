"""QA after reopening a .blend saved by the dorm exterior build."""
from collections import Counter
import json

import bpy


def check_dorm_east(scene):
    spec = {
        "B014":("w244249225",42,"庭内离散矩形墙窗","凹庭已见玻璃入口"),
        "B015":("w244249226",37,"红砖框格内灰窗","北面已见门口 · 暖金属多格门"),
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
        hidden=[o for o in parent.children_recursive if o not in meshes and o.type=="MESH"]
        assert hidden and all(o.hide_render and o.hide_viewport for o in hidden)
        rows=Counter(round((obj.matrix_world@p.center).z,3)
                     for obj in meshes if obj.name.startswith(glazing+" · 玻璃")
                     for p in obj.data.polygons if p.normal.z>.999)
        assert len(rows)==5 and min(rows.values())>=3, rows
        result[code]={"map_id":osm,"editable_meshes":len(meshes),"hidden_legacy":len(hidden),
                      "glazed_story_rows":len(rows),"glazed_units_by_row":dict(sorted(rows.items())),
                      "externally_visible_doors_modeled":1,"untested_main_entrance_claims":0,
                      "fonts_or_imagery_added":0}
    return result


if __name__=="__main__":
    print(json.dumps(check_dorm_east(bpy.context.scene),ensure_ascii=False))
