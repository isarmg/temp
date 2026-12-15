"""Readback text, geometry, colors, facing, and visibility at the photo-matched corner."""
import gzip,json,sys
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_teach12_sign import BLUE,INK,KEY,OLD,SCOPE,VIEW,reference_pose,display_pose

def check_teach12_sign(scene,layers):
    root=bpy.data.collections[SCOPE]
    p=display_pose(layers)
    inv=p.inverted()
    old_inv=reference_pose(layers).inverted()
    n=(p.to_3x3()@Vector((0,0,1))).normalized()
    owner,=[o for o in scene.objects if o.get("档案编号")=="B019"]
    assert owner.get("地图ID")==KEY and n.x<-.99
    assert len(root.objects)==7 and all(o.parent==owner and not o.library and not o.animation_data
               and not o.hide_viewport and not o.hide_render and not o.get("档案编号")
               and not o.get("立面归属") for o in root.objects)
    labels={o.data.body:o for o in root.objects if o.type=="FONT"}
    assert set(labels)=={"教12楼","12"}
    dg=bpy.context.evaluated_depsgraph_get()
    eye=Vector(VIEW[1])
    text_hits={}
    for label,ob in labels.items():
        assert ob.data.font.packed_file and ob.data.font.filepath=="//Teach12PlacardSans.otf"
        assert (ob.matrix_world.to_3x3()@Vector((0,0,1))).normalized().dot(n)>.999
        q=ob.evaluated_get(dg);m=q.to_mesh()
        assert len(m.polygons)>(110 if label=="教12楼" else 20)
        # Probe every occupied horizontal glyph-zone from the final street camera.
        # Use multiple candidates in each zone to avoid grazing a tessellation edge.
        good=set()
        bounds=[v.co.x for v in m.vertices]
        x0,x1=min(bounds),max(bounds)
        zones=4 if label=="教12楼" else 2
        for f in m.polygons:
            if f.normal.z<.5:continue
            zone=min(zones-1,int(zones*(f.center.x-x0)/(x1-x0)))
            if zone in good:continue
            dest=ob.matrix_world@f.center
            dd=dest-eye
            ok,hit,_,_,h,_=scene.ray_cast(dg,eye,dd.normalized(),distance=dd.length+.005)
            if ok and h==ob:good.add(zone)
            if len(good)==zones:break
        assert len(good)==zones,(label,good)
        text_hits[label]=len(good)
        q.to_mesh_clear()
    assert (inv@labels["教12楼"].matrix_world.translation).x<-.2
    assert (inv@labels["12"].matrix_world.translation).x>.30
    old=[o for o in owner.children if o.name.startswith(OLD)]
    assert len(old)==5 and sum(len(o.data.polygons) for o in old)==root["保留旧北牌面数"]
    assert all(not (abs((old_inv@(o.matrix_world@v.co)).x)<.82 and abs((old_inv@(o.matrix_world@v.co)).y)<.34
                   and abs((old_inv@(o.matrix_world@v.co)).z)<.25) for o in old for v in o.data.vertices)
    def ray(local,which):
        src=p@Vector((*local,.92))
        ok,pt,_,_,obj,_=scene.ray_cast(dg,src,-n,distance=.94)
        assert ok and obj.name.startswith(which),(obj.name if obj else None)
        return obj
    left=ray((-.52,-.153),"教12西北门牌 · 左半钴蓝")
    right=ray((.555,-.179),"教12西北门牌 · 浅灰白整板")
    assert max(abs(left.data.materials[0].diffuse_color[i]-BLUE[i]) for i in range(3))<.001
    assert max(abs(labels["12"].data.materials[0].diffuse_color[i]-INK[i]) for i in range(3))<.001
    # A sightline from the photographed north-west approach must hit the plaque,
    # not a nearby wall, a window sash, or an accidental mesh from the other door.
    eye=Vector(VIEW[1])
    target=p@Vector((-.48,-.157,.069))
    d=target-eye
    ok,pt,_,_,obj,_=scene.ray_cast(dg,eye,d.normalized(),distance=d.length+.05)
    assert ok and obj==left, (obj.name if obj else None)
    # At the rear of the full plate the actual original wall begins at +4 mm
    # in the new basis, so the plate is flush and not hung in front of the wall.
    v=[p.inverted()@(right.matrix_world@vv.co) for vv in right.data.vertices]
    assert abs(min(a.z for a in v))<.001
    wall,=[o for o in owner.children if o.name=="B019 · 教12楼 · 南北正面"]
    tree=BVHTree.FromPolygons([wall.matrix_world@v.co for v in wall.data.vertices],
                              [tuple(f.vertices) for f in wall.data.polygons])
    for x in (-.42,0,.42):
        point,*_=tree.ray_cast(p@Vector((x,0,.018)),-n,.025)
        assert point is not None and abs((inv@point).z-.004)<.002
    assert bpy.data.texts.get("教12门牌 · 替代字体及 SIL OFL")
    return {"archive":"B019","way":KEY,"packed_editable_texts":sorted(labels),
            "old_west_polygons_replaced":root["仅移除旧西牌面数"],
            "old_north_polygons_preserved":root["保留旧北牌面数"],
            "plate_mesh_parts":5,"outward_visible_rays":3,"text_visibility_zones":text_hits,"mounted_to_wall":True}

if __name__=="__main__":
    p=Path(sys.argv[sys.argv.index("--")+1]).resolve()
    r=p.parents[2];sys.path[:0]=[str(r),str(r/"lod"),str(r/"lod/campus-finish")]
    with gzip.open(p,"rt") as f:d=json.load(f)
    print("TEACH12_SIGN_QA",json.dumps(check_teach12_sign(bpy.context.scene,d),ensure_ascii=False))
