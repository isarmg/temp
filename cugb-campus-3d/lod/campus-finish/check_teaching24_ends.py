"""Reopen the .blend and ray-test only new, visually verified east façades."""
import gzip
import json
from pathlib import Path
import sys

import bpy

sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_teaching24_ends import SCOPE,MARKER,faces,b009_bays,b029_bays

def check_teaching24_ends(scene,layers):
    g=bpy.data.collections[SCOPE]
    fs=faces(layers)
    result={}
    dg=bpy.context.evaluated_depsgraph_get()
    for sub in g.children:
        code=sub.name[:4]
        e=fs[code]
        owner,=[o for o in scene.objects if o.get("档案编号")==code]
        assert all(o.parent==owner and o.get(MARKER)==code and o.type=="MESH" and
                   o.library is None and not o.hide_render and not o.hide_viewport
                   and len(o.data.polygons)>0 and not o.animation_data for o in sub.all_objects)
        assert not any("门" in o.name or "标牌" in o.name for o in sub.all_objects)
        assert any(o.name.startswith("明装深灰雨水管") for o in sub.objects)
        def expect(u,z,key):
            hit,point,_,_,obj,_=scene.ray_cast(dg,e.p(u,1.10,z),-e.n,distance=1.07)
            assert hit and obj.get(MARKER)==code and obj.name.startswith(key),(code,u,z,obj.name if obj else '')
            assert .10 < (point-e.a).dot(e.n)<.41
        if code=="B009":
            for u in b009_bays(e):
                expect(u+.19,2.40,"教2东 · 首层平窗 · 窗面玻璃")
                expect(u+.19,5.44,"教2东 · 上层带框窗 · 窗面玻璃")
            expect(1.50,2.40,"暖红砖墙")
            result[code]={"editable_meshes":len(sub.objects),"window_rays":14,"plain_bay_rays":1}
        else:
            for u in b029_bays(e):
                expect(u+.13,8.67,"教4东 · 红砖间深色窗 · 窗面玻璃")
            expect(11.20,8.55,"暖红砖墙")
            result[code]={"editable_meshes":len(sub.objects),"window_rays":2,"plain_bay_rays":1}
    assert set(result)=={"B009","B029"}
    return result

if __name__=="__main__":
    args=sys.argv[sys.argv.index("--")+1:]
    p=Path(args[args.index("--layers")+1] if "--layers" in args else args[0]).resolve()
    root=p.parents[2]
    sys.path[:0]=[str(root),str(root/"lod"),str(root/"lod/campus-finish")]
    with gzip.open(p,"rt") as f: layers=json.load(f)
    print("TEACHING24_ENDS_QA",json.dumps(check_teaching24_ends(bpy.context.scene,layers),ensure_ascii=False))
