"""After reopening a Blend, assert the north facade glass is present and unobstructed."""
from pathlib import Path
import sys
import bpy
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_history_museum_north import TITLE, SOURCES

def check_museum_north(s):
    bpy.context.window.scene=s
    root,=[o for o in s.objects if o.get("档案编号")=="B065"]
    col=bpy.data.collections[TITLE]
    assert root.get("北面横窗依据") and root.get("西立面馆名")=="校史館" and root.get("东立面依据")
    assert all(col.get(label,"").endswith(f"/{mat}/imgs/mobile_{face}.jpg") for mat,face,label in SOURCES)
    meshes=[o for o in col.all_objects if o.type=="MESH"]
    assert meshes and all(o.parent==root and not o.hide_render for o in meshes)
    assert all(195.7<(o.matrix_world@v.co).y<196.4 for o in meshes for v in o.data.vertices)
    deps=bpy.context.evaluated_depsgraph_get()
    for x in (148.,150.,152.):
        hit=s.ray_cast(deps,Vector((x,197,2.04)),Vector((0,-1,0)),distance=2)
        assert hit[0] and hit[4] in meshes and "烟灰玻璃" in hit[4].name,(x,hit[4].name if hit[0] else None)
    assert s.objects["校史馆 · 北面横窗"].type=="CAMERA"
    return {"editable_meshes":len(meshes),"glazing_rays":3}
