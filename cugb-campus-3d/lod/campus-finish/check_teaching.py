"""Run on a previously assembled file with Blender --python-exit-code 41."""
import gzip
import json
from pathlib import Path
import sys

import bpy
from mathutils import Vector

IDS = {"B105": "w1213749876", "B019": "w299166720"}


def check(scene, data, expected_rooms=21):
    bpy.context.window.scene=scene
    deps = bpy.context.evaluated_depsgraph_get()
    assert not bpy.data.actions and not bpy.data.libraries
    assert all(i.packed_file for i in bpy.data.images if i.source=="FILE")
    assert len(bpy.data.scenes)==expected_rooms+1 and scene["体育馆室内场景数"]==expected_rooms
    assert len({o.get("档案编号") for o in scene.objects if not o.get("东区单栋例外") and o.get("档案编号")
                and (o.get("校区边界内") or o.get("档案编号")=="B023")})==55
    result={}
    sc=data["scope"]
    for code,key in IDS.items():
        root,=[o for o in scene.objects if o.get("档案编号")==code]
        assert root.get("地图ID")==key
        assert not len(root.evaluated_get(deps).data.vertices), "The old solid block must be masked"
        objs=[o for o in scene.objects if o.get("立面归属")==code]
        assert objs and all(o.parent==root and o.type=="MESH" and len(o.data.polygons)
                            and not o.hide_render and not o.hide_viewport
                            and not o.get("档案编号") and not o.get("地图ID") for o in objs)
        assert all(o.hide_render and o.hide_viewport for o in root.children
                   if " · 示意门窗" in o.name and key in o.name)
        assert all(not o.data.validate(verbose=False) for o in objs)
        for obj in objs:
            m=obj.matrix_world
            for v in obj.data.vertices:
                p=m@v.co
                assert p.x>=sc["boundary_x_at_y_zero_m"]+p.y*sc["x_per_y_slope"]-.013
        result[code]=dict(meshes=len(objs),vertices=sum(len(o.data.vertices) for o in objs),
                          faces=sum(len(o.data.polygons) for o in objs))
    def cast(a,b):
        delta=Vector(b)-Vector(a)
        return scene.ray_cast(deps,Vector(a),delta.normalized(),distance=delta.length)
    a,b=(205.1,207.02,1.65),(181.63,207.14,1.65)
    assert not cast(a,b)[0] and not cast(b,a)[0], "The southern throughway must remain open"
    hit,_,_,_,obj,_=cast((205.1,209.98,1.65),(181.63,210.17,1.65))
    assert hit and obj.get("立面归属")=="B105", "The adjacent stone wall must remain solid"
    result["B105_passage"]="open in both directions; adjacent wall solid"
    return result


if __name__=="__main__":
    layers=Path(__file__).resolve().parents[1]/"conference-east"/"scope-layers.json.gz"
    if "--" in sys.argv:
        layers=Path(sys.argv[sys.argv.index("--")+1])
    with gzip.open(layers,"rt") as f:data=json.load(f)
    scene=next(s for s in bpy.data.scenes if s.name.startswith("主场景"))
    print(json.dumps(check(scene,data),ensure_ascii=False))
