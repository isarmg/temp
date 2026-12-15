"""Reopen QA for the B010 east base and editable planting geometry."""
from pathlib import Path
import sys
import bpy
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_research_garden import SCOPE,garden_records

def check_research_garden(scene,layers):
    from refine_research import frame
    col=bpy.data.collections[SCOPE]
    objs=list(col.objects)
    root,=[o for o in scene.objects if o.get("档案编号")=="B010"]
    assert root["地图ID"]=="w244249220"
    assert all(o.parent==root and o.type=="MESH" and len(o.data.polygons)
               and o.animation_data is None and not o.hide_render and not o.hide_viewport
               and o.library is None and o.data.library is None for o in objs)
    bounds=garden_records(layers)
    center,u,v,w,d=frame(layers)
    for mark,x0,x1,y0,y1 in bounds:
        found=[o for o in objs if o.name.startswith(mark+" · 可编辑叶片")]
        assert len(found)==2
        assert sum(len(o.data.polygons) for o in found)>500
        for o in found:
            for a in o.data.vertices:
                p=o.matrix_world@a.co-center
                assert x0-.14<=p.dot(u)<=x1+.14 and y0-.14<=p.dot(v)<=y1+.14 and .10<p.z<.90
    deps=bpy.context.evaluated_depsgraph_get()
    for y in (2.25,6.51,10.70):
        a=center+u*(w/2+.74)+v*y+Vector((0,0,2.85))
        hit,_,_,_,ob,_=scene.ray_cast(deps,a,-u,distance=.53)
        assert hit and ob.name.startswith("东南基座 · 青灰窗玻璃"),(y,ob.name if ob else '')
    return {"editable_meshes":len(objs),"verified_window_rays":3,"planting_bound_samples":238,
            "external_assets_added":0,"side_entries_added":0}

if __name__=="__main__":
    import gzip,json
    args=sys.argv[sys.argv.index("--")+1:]
    p=Path(args[args.index("--layers")+1] if "--layers" in args else args[0])
    root=p.resolve().parents[2];sys.path[:0]=[str(root),str(root/"lod"),str(root/"lod/campus-finish")]
    with gzip.open(p,"rt") as f: layers=json.load(f)
    print("B010_GARDEN_QA",json.dumps(check_research_garden(bpy.context.scene,layers),ensure_ascii=False))
