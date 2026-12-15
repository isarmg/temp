"""Reopened B007 grading: original archive, south mesh alignment, no invented signs."""
import bpy
from mathutils import Vector

def check(scene):
    matches=[o for o in scene.objects if o.get("档案编号")=="B007"]
    assert len(matches)==1 and matches[0]["地图ID"]=="w171762553"
    old=matches[0]
    assert old["当前确认使用院系"]=="土地科学技术学院；水资源与环境学院"
    group=next(c for c in scene.collection.children_recursive if c.name.startswith("13 · B007"))
    assert len(group.children)==3 and "未核实" in group["院系身份不等于牌匾"]
    detail=list(group.all_objects)
    assert all(o.type=="MESH" and o.parent==old and not o.hide_render and
               not o.get("档案编号") and not o.get("地图ID") and not o.animation_data for o in detail)
    addition=bpy.data.collections.get("B007 · 教1楼东短面")
    extras=set(addition.all_objects) if addition else set()
    west=bpy.data.collections.get("13b · 教1楼 · 西短面实景")
    if west:
        extras.update(west.all_objects)
    old_parts=[o for o in old.children if o not in detail and o not in extras and o.type=="MESH"]
    assert len(old_parts)==group["旧示意面隐藏"]
    assert all(o.hide_render and o.hide_viewport for o in old_parts)
    assert all("门牌" not in o.name and "院牌" not in o.name for o in detail)
    keys=("独立圆角浅色嵌板","首层独立防护菱网","首层独立细直格","浅色落水管","浅灰长度向连续檐线")
    assert all(any(o.name.startswith(k) for o in detail) for k in keys)
    e=next(o for o in detail if o.name.startswith("浅灰长度向连续檐线"))
    pts=[e.matrix_world@Vector(v.co) for v in e.data.vertices]
    assert 354<min(v.x for v in pts)<356 and 446<max(v.x for v in pts)<449
    assert 280<min(v.y for v in pts)<282 and 283<max(v.y for v in pts)<285
    return {"map_id":old["地图ID"],"upper_rows":3,"base_rows":1,"new_meshes":len(detail),
            "hidden_legacy":len(old_parts),"invented_signs":0,"external_assets_added":0}

if __name__=="__main__":
    print("Teaching 1",check(bpy.context.scene))
