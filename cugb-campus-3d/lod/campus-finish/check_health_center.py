"""Verify reopened B031: real OSM footprint, readable signs, and glass orientation."""
import gzip,json,sys
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_health_center import ID, KEY, SCOPE, MAIN, HEALTH, UNIVERSITY, geometry, apron_geometry, road_west

def check_health_center(scene,scoped,full):
    r,q,s,e=geometry(full)
    assert KEY not in {d["key"] for d in scoped["buildings"]}
    g=bpy.data.collections[SCOPE]
    owner,=[o for o in g.objects if o.get("地图ID")==KEY]
    assert owner["档案编号"]==ID and owner.get("校区边界内") and owner.get("东区单栋例外")
    assert not owner.library and owner.type=="MESH"
    assert not any(o!=owner and o.get("档案编号")==ID for o in scene.objects)
    true=[owner.matrix_world@v.co for v in owner.data.vertices]
    assert len(true)==8
    for p in q:
        assert sum((x.xy-p.xy).length<.001 for x in true)==2
    assert abs(owner.dimensions.z-.424)<.001
    assert r["area"]==585.49 and r["height"]==11.2
    polys=list(g.all_objects)
    assert all(o.parent==owner and not o.library and not o.animation_data and not o.hide_render
               for o in polys if o!=owner)
    signs={o.data.body.replace("\n",""):o for o in polys if o.type=="FONT"}
    assert set(signs)=={MAIN,UNIVERSITY,HEALTH}
    dg=bpy.context.evaluated_depsgraph_get()
    for key,o in signs.items():
        normal=Vector(o.matrix_world.to_3x3()@(Vector((0,0,1)))).normalized()
        assert normal.dot(e.n if key==MAIN else s.n)>.99
        assert o.data.font.packed_file and o.data.font.filepath.startswith("//")
        f=o.evaluated_get(dg).to_mesh()
        assert len(f.polygons)>48
        o.evaluated_get(dg).to_mesh_clear()
    def ray(f,u,z,classname,depth=.20):
        x,loc,_,_,obj,_=scene.ray_cast(dg,f.p(u,.89,z),-f.n,distance=.86)
        assert x and obj.parent==owner and obj.name.startswith(classname),(u,z,obj.name if obj else None)
        assert abs((loc-f.a).dot(f.n)-depth)<.10,(z,loc.y)
    for k in range(8):
        for z in (1.26,4.18,7.02):
            ray(e,(k+.55)*e.w/8,z,"校医院幕墙 · 青灰独立玻璃片",.231)
    for u in (s.w-4.15,s.w-1.91):
        ray(s,u,6.00,"校医院幕墙 · 青灰独立玻璃片",.231)
    for v in (2.25,5.25,8.25):
        ray(s,(s.w-4.95)*v/11,7.81,"校医院南翼 · 暖砖外墙",.07)
    def grade(f,u,v):
        ok,pt,_,_,obj,_=scene.ray_cast(dg,f.p(u,v,1.01),Vector((0,0,-1)),distance=1.09)
        assert ok and obj.parent==owner and obj.name.startswith("校医院 · 原东界外一栋的局部接地基面")
        assert abs(pt.z+.016)<.001
    for u,d in ((8,5),(17,9),(s.w-.9,8)):
        grade(s,u,d)
    for i in (3,9):
        grade(e,i,2.1)
    ring,splice=apron_geometry(scoped,full,q)
    slab,=[o for o in g.objects if o.name.startswith("校医院 · 原东界外一栋的局部接地基面")]
    slab_vertices=[slab.matrix_world@v.co for v in slab.data.vertices]
    assert len(slab_vertices)==len(ring)*2
    assert min(p.z for p in slab_vertices)<-.020
    for p,(y,key) in zip(ring[2:],splice):
        west=road_west(scoped,key,y)
        assert abs(p.x-west-.065)<.00001
        assert any((p.xy-v.xy).length<.001 for v in slab_vertices)

    assert any(o.name.startswith("校医院幕墙 · 转角通高连缝柱") for o in polys)
    assert bpy.data.texts.get("校医院牌 · 活字替代及 SIL OFL")
    return {"archive":ID,"source_way":KEY,"osm_area":r["area"],
            "native_mesh_parts":sum(o.type=="MESH" for o in polys),
            "editable_sign_runs":len(signs),"east_glass_rays":24,
            "south_glass_rays":2,"south_brick_rays":3,"ground_rays":5,"road_joins":len(splice),"dorm_y_clearance_m":round(269.202-ring[-1].y,2)}

if __name__=="__main__":
    p=Path(sys.argv[sys.argv.index("--")+1]).resolve()
    sys.path[:0]=[str(p),str(p/"lod"),str(p/"lod/campus-finish")]
    with gzip.open(p/"model/campus-layers.json.gz","rt") as f:full=json.load(f)
    with gzip.open(p/"lod/conference-east/scope-layers.json.gz","rt") as f:scoped=json.load(f)
    print("HEALTH_CENTER_QA",json.dumps(check_health_center(bpy.context.scene,scoped,full),ensure_ascii=False))
