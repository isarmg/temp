"""Reopen the generated Blend and validate B065 geometry and physical occlusion."""
from pathlib import Path
import sys
import bpy
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_history_museum_east import SOURCES, TITLE, VIEW_NAMES

def check_museum_east(s):
    bpy.context.window.scene=s
    root,=[o for o in s.objects if o.get("档案编号")=="B065"]
    col=bpy.data.collections[TITLE]
    assert root.get("西立面馆名")=="校史館" and root.get("东立面依据")
    assert all(col.get(label,"").endswith(f"/{mat}/imgs/mobile_{face}.jpg") for mat,face,label in SOURCES)
    meshes=[o for o in col.all_objects if o.type=="MESH"]
    for o in meshes:
        assert o.parent==root and len(o.data.vertices)>0 and not o.hide_render
        assert all(160.45 < (o.matrix_world@v.co).x < 163.1 for v in o.data.vertices),o.name
    for token in ([f"东竖窗{i} · 可编辑玻璃" for i in range(1,6)]+
                  [f"东口{i} · 浅灰玻璃片" for i in (1,4)]+
                  [f"东面底层连续窗{x} · 可编辑玻璃" for x in "上下"]):
        assert any(token in o.name for o in meshes),token
    deps=bpy.context.evaluated_depsgraph_get()
    for y,z in ((178.17,4.97),(178.65,1.15)):
        hit=s.ray_cast(deps,Vector((164,y,z)),Vector((-1,0,0)),distance=4)
        assert hit[0] and hit[4] in meshes,(y,z,hit[4].name if hit[0] else None)
    assert s.objects["校史馆 · "+VIEW_NAMES["museum-east"]].type=="CAMERA"
    return {"editable_meshes":len(meshes),"facade_rays":2,"windows":5,"canopies":2}
