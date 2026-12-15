"""Reopen an assembled Blender file and validate B036 identity/visible detailing."""
import bpy
from mathutils import Vector

def check(scene):
    originals=[o for o in scene.objects if o.get("档案编号")=="B036"]
    assert len(originals)==1 and originals[0]["地图ID"]=="w627109330"
    parent=originals[0]
    assert parent["校方地上楼层"]==4
    group=next(c for c in scene.collection.children_recursive if c.name.startswith("11 · B036 餐饮中心"))
    detail=list(group.all_objects)
    assert all(o.parent==parent and not o.hide_render and not o.get("档案编号") and
               not o.get("地图ID") and not o.animation_data for o in detail)
    legacy=[o for o in parent.children_recursive if o not in detail and o.type=="MESH"]
    assert len(legacy)==group["替换旧罩面网格数"] and legacy
    assert all(o.hide_render and o.hide_viewport for o in legacy)
    new_signs=sorted((o for o in detail if o.type=="FONT"),
                     key=lambda o:o.matrix_world.translation.x,reverse=True)
    assert "".join(o.data.body for o in new_signs)=="地大餐饮中心"
    assert all(o.data.font.packed_file and o.matrix_world.translation.y>221.86 for o in new_signs)
    assert bpy.data.texts.get("B036 字牌替代字形 · SIL OFL")
    assert all(o.data.body not in ("学一餐厅","学二餐厅") for o in new_signs)
    def coords(o):
        return [o.matrix_world@Vector(v.co) for v in o.data.vertices]
    curve=next(o for o in detail if o.name.startswith("餐饮楼弧面玻璃"))
    vertices=coords(curve)
    assert -54<min(v.x for v in vertices)<-47 and 176<min(v.y for v in vertices)<201
    plaza=next(o for o in scene.objects if o.name.startswith("错缝花岗岩板 · "))
    assert max(v.x for v in vertices)<min(v.x for v in coords(plaza))
    steps=next(o for o in detail if o.name.startswith("北门 · 四级石板踏步"))
    levels=sorted({round(v.z,2) for v in coords(steps)})
    assert levels==[0,.14,.28,.42,.56]
    assert min(v.y for v in coords(steps))>221.75 and max(v.y for v in coords(steps))<224.1
    return {"retained_map_id":parent["地图ID"],"storeys":4,
            "new_meshes":sum(o.type=="MESH" for o in detail),"hidden_legacy_meshes":len(legacy),
            "readable_glyphs":len(new_signs),"north_steps":len(levels)-1,
            "outside_plaza_tiles":True,"external_fonts":0}

if __name__=="__main__":
    print("B036 fixed alignment:",check(bpy.context.scene))
