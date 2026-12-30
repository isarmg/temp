"""Check the saved canteens, including geometric visibility from all three approaches."""
import gzip
import json
from pathlib import Path
import sys
import bpy,bmesh
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from refine_canteens import VIEWS, SITES, HALAL_WING_END, HALAL_ROOF_JOIN, HALAL_ROOF_EAVE, HALAL_ROOF_PEAK, STAFF_ROOF_START, STAFF_ROOF_RIDGE_START, STAFF_ROOF_NORTH_RUN, STAFF_ROOF_EAVE, STAFF_ROOF_PEAK, STAFF_ROOF_OVERHANG, STAFF_ROOF_THICKNESS


def check_canteens(scene,data,cameras=True):
    bpy.context.window.scene=scene
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    report={}
    portals={"staff-south":("B022","南出口 · 正门玻璃",(0,-1,0)),
             "staff-east":("B022","东入口 · 正门玻璃",(1,0,0)),
             "canteen-east":("B027","东门玻璃",(1,0,0))}
    def tagged(code,label):
        return scene.objects[code+" · "+label]
    for code,(osm,order,title,refs,_) in SITES.items():
        root,=[o for o in scene.objects if o.get("档案编号")==code]
        assert root["地图ID"]==osm and root["全景别名"]==title and root["餐厅校对"]==refs
        group,=[c for c in scene.collection.children_recursive if c.name.startswith(code+" · "+title)]
        assert not group.hide_render and not group.hide_viewport
        rec,=[o for o in data["buildings"] if o.get("archive_code")==code]
        assert rec["key"]==osm and len(rec["polygon"][0])==4
        raw=[root.matrix_world@v.co for v in root.data.vertices]
        for xy in rec["polygon"][0]:
            assert min((p.xy-Vector(xy)).length for p in raw)<.005
        assert any(m.type=="MASK" and m.invert_vertex_group for m in root.modifiers)
        assert not root.evaluated_get(dg).data.polygons
        old,=[o for o in root.children if o.name.endswith(" · 示意门窗")]
        assert old.hide_render and old.hide_viewport
        assert len(group.objects)>36
        for o in group.objects:
            assert o.type=="MESH" and o.parent==root and o["立面归属"]==code
            assert not o.hide_render and not o.hide_viewport and len(o.data.polygons)
            assert o.get("判断依据")==refs and o["估测"]
            assert not o.animation_data and not o.data.shape_keys and len(o.data.materials)==1
            assert not any(n.type=="TEX_IMAGE" for n in o.data.materials[0].node_tree.nodes)
        ridge=tagged(code,("南部" if code=="B022" else "东部")+" · 脊瓦")
        assert 5.8<max((ridge.matrix_world@v.co).z for v in ridge.data.vertices)<6.29
        report[code]={"editable_meshes":len(group.objects),"footprint_anchors":4,
                      "old_grid_hidden":True,"visible_door_leaves":0}
        if code=="B022":
            assert root.get("B022实景四坡屋面")
            assert abs(root["B022主屋名义南端进深 m"]-STAFF_ROOF_START)<.0001
            a,r,rb,ab=(Vector((*rec["polygon"][0][i],.066))for i in order)
            width=(r-a).length;half=width/2
            length=((rb-r).length+(ab-a).length)*.5
            def point(x,d,z):
                return a.lerp(ab,d/length).lerp(r.lerp(rb,d/length),.5+x/width)+Vector((0,0,z))
            assert abs(root["B022主屋红瓦名义全宽 m"]-(width+2*STAFF_ROOF_OVERHANG))<.0001
            roof=tagged(code,"主屋整宽四坡红瓦")
            bm=bmesh.new();bm.from_mesh(roof.data)
            assert all(e.is_manifold for e in bm.edges)and abs(bm.calc_volume(signed=True))>1.,roof.name
            bm.free()
            bvh=BVHTree.FromPolygons([roof.matrix_world@v.co for v in roof.data.vertices],
                                    [tuple(p.vertices)for p in roof.data.polygons])
            # Derive an independent north/south hipped control roof
            # directly from the exact archived four corners, not a flat
            # local height formula that ignores the skewed footprint.
            e=STAFF_ROOF_EAVE;h=STAFF_ROOF_PEAK
            a0=-half-STAFF_ROOF_OVERHANG;b0=half+STAFF_ROOF_OVERHANG
            d0=STAFF_ROOF_START;d1=length+.14
            r0=STAFF_ROOF_RIDGE_START;r1=length-STAFF_ROOF_NORTH_RUN
            control=[point(x,d,z)for x,d,z in ((a0,d0,e),(b0,d0,e),(b0,d1,e),(a0,d1,e),(0.,r0,h),(0.,r1,h))]
            reference=BVHTree.FromPolygons(control,[(0,1,4),(1,2,5),(1,5,4),(2,3,5),(3,0,4),(3,4,5)])
            probes=0
            for i in range(17):
                x=-half+.13+(width-.26)*i/16
                for j in range(27):
                    d=d0+.18+(length-d0-.32)*j/26
                    q,n,*_=bvh.ray_cast(point(x,d,7.),Vector((0,0,-1)),4.)
                    expected,*_=reference.ray_cast(point(x,d,7.),Vector((0,0,-1)),4.)
                    assert q is not None and expected is not None and abs(q.z-expected.z)<.0002 and n.z>.6,(x,d,q,expected)
                    q2,*_=bvh.ray_cast(point(x,d,3.45),Vector((0,0,1)),3.)
                    assert q2 is not None and abs((q.z-q2.z)-STAFF_ROOF_THICKNESS)<.003,(x,d,q2)
                    probes+=2
            # Both actual hips and the long center ridge are verified,
            # and the old full-width northern flat roof cannot be present.
            s0,*_=bvh.ray_cast(point(0,d0+.20,7.),Vector((0,0,-1)),4.)
            n0,*_=bvh.ray_cast(point(0,length-.18,7.),Vector((0,0,-1)),4.)
            r,*_=bvh.ray_cast(point(0,(r0+r1)/2,7.),Vector((0,0,-1)),4.)
            assert s0 is not None and n0 is not None and r is not None
            assert s0.z<e+.30 and n0.z<e+.35 and r.z>h+.05
            assert "B022 · 北端 · 平顶" not in scene.objects
            assert "B022 · 长墙坡瓦" not in scene.objects
            assert tagged(code,"南部 · 山面逐层百叶").data.polygons
            report[code]["verified_full_width_hip_roof_rays"]=probes+3
            report[code]["nominal_full_roof_width_m"]=round(width+2*STAFF_ROOF_OVERHANG,3)
            report[code]["nominal_hip_roof_length_m"]=round(d1-d0,3)
        if code=="B027":
            assert root.get("B027实景屋面校对")
            assert abs(root["B027东端短附翼名义长 m"]-HALAL_WING_END)<.0001
            assert abs(root["B027整宽红瓦起点 m"]-HALAL_ROOF_JOIN)<.0001
            a,r,rb,ab=(Vector((*rec["polygon"][0][i],.066))for i in order)
            width=(r-a).length;half=width/2
            length=((rb-r).length+(ab-a).length)*.5
            def point(x,d,z):
                return a.lerp(ab,d/length).lerp(r.lerp(rb,d/length),.5+x/width)+Vector((0,0,z))
            roof=tagged(code,"东部坡瓦")
            bm=bmesh.new();bm.from_mesh(roof.data)
            assert all(e.is_manifold for e in bm.edges)and abs(bm.calc_volume(signed=True))>1.,roof.name
            bm.free()
            bvh=BVHTree.FromPolygons([roof.matrix_world@v.co for v in roof.data.vertices],
                                    [tuple(p.vertices)for p in roof.data.polygons])
            # Independently reconstruct the two control planes from the
            # exact archived skew footprint. A bilinear local-coordinate
            # height formula alone differs by a few mm from the actual
            # triangulated roof when the map quadrilateral is not square.
            eave=HALAL_ROOF_EAVE-.26*(HALAL_ROOF_PEAK-HALAL_ROOF_EAVE)/half
            coordinates=[point(x,d,z)for d in (HALAL_ROOF_JOIN,length+.14)
                         for x,z in ((-half-.26,eave),(0.,HALAL_ROOF_PEAK),(half+.26,eave))]
            reference=BVHTree.FromPolygons(coordinates,[(0,1,4,3),(1,2,5,4)])
            probes=0
            # The entire central/rear gable must be real, continuous,
            # full width with its centered ridge and physical thickness.
            for i in range(17):
                x=-half+.08+(width-.16)*i/16
                for j in range(23):
                    d=HALAL_ROOF_JOIN+.20+(length-HALAL_ROOF_JOIN-.45)*j/22
                    q,n,*_=bvh.ray_cast(point(x,d,7.),Vector((0,0,-1)),4.)
                    z=.066+HALAL_ROOF_PEAK-(HALAL_ROOF_PEAK-HALAL_ROOF_EAVE)*abs(x)/half
                    expected,*_=reference.ray_cast(point(x,d,7.),Vector((0,0,-1)),4.)
                    assert q is not None and expected is not None and abs(q.z-expected.z)<.0002 and n.z>.65,(x,d,q,expected)
                    assert abs(q.z-z)<.030,(x,d,q,z)
                    q2,*_=bvh.ray_cast(point(x,d,3.50),Vector((0,0,1)),3.)
                    assert q2 is not None and abs((q.z-q2.z)-.085)<.003,(x,d,q2)
                    probes+=2
            # The retained low annex must remain short; the prior full
            # 45m fictitious flat roof must no longer be present.
            u=(r-a).normalized();v=Vector((-u.y,u.x,0))
            wing=tagged(code,"砖附翼")
            ds=[(wing.matrix_world@p.co-a).dot(v)for p in wing.data.vertices]
            flat=tagged(code,"砖附翼 · 平顶")
            fs=[(flat.matrix_world@p.co-a).dot(v)for p in flat.data.vertices]
            assert HALAL_WING_END-.12<max(ds)<HALAL_WING_END+.12
            assert max(fs)<HALAL_WING_END+.30
            assert tagged(code,"后段整宽续接砖体").data.polygons
            report[code]["verified_full_width_roof_rays"]=probes
            report[code]["short_flat_annex_nominal_m"]=HALAL_WING_END
            report[code]["visible_roof_length_m"]=round(length-HALAL_ROOF_JOIN,2)
    for key,(code,label,outward) in portals.items():
        name,eye,aim,lens=VIEWS[key]
        eye=Vector(eye)
        if cameras:
            cam=scene.objects[name]
            assert cam.type=="CAMERA" and (cam.matrix_world.translation-eye).length<.001
            assert abs(cam.data.lens-lens)<.001 and cam.animation_data is None
            assert (cam.matrix_world.to_quaternion()@Vector((0,0,-1))).dot(
                    (Vector(aim)-eye).normalized())>.99999
        pane=tagged(code,label)
        assert len(pane.data.vertices)==16 and len(pane.data.polygons)==12
        faces=[p for p in pane.data.polygons if (
            pane.matrix_world.to_3x3()@p.normal).normalized().dot(Vector(outward))>.99]
        assert len(faces)==2
        for face in faces:
            down=.57 if code=="B027" else .34  # below the different door crossbars
            point=pane.matrix_world@face.center-Vector((0,0,down))
            if cameras:
                q=world_to_camera_view(scene,cam,point)
                assert q.z>0 and .08<q.x<.92 and .08<q.y<.92
            v=point-eye
            hit,_,_,_,obj,_=scene.ray_cast(dg,eye,v.normalized(),distance=v.length+.015)
            assert hit and obj==pane,(key,obj and obj.name,tuple(point))
            report[code]["visible_door_leaves"]+=1
    for name,want in (("南出口 · 出口笔画",22),("东入口 · 入口笔画",18)):
        assert len(tagged("B022",name).data.vertices)==want*8
    assert len(tagged("B022","两侧短坡").data.vertices)==16
    assert len(tagged("B022","双侧草坪").data.vertices)==16
    assert len(tagged("B027","附翼侧门").data.vertices)==8
    assert len(tagged("B027","细挑篷").data.vertices)==8
    assert len(tagged("B027","附翼侧窗 · 斜网").data.polygons)>50
    assert len(tagged("B027","东部 · 山面逐层百叶").data.vertices)>=26*8
    assert not any(o.type=="FONT" for o in scene.objects if o.get("立面归属") in SITES)
    # Geometric sanity: paths lead through the stone surface, not grass or old walls.
    for code,expected,x,y in (("B022","南接道",23.15,244.2),
                              ("B022","入口石道",34.,262.6),
                              ("B027","东门前石板",33.,288.5)):
        hit,p,_,_,obj,_=scene.ray_cast(dg,(x,y,.6),(0,0,-1),distance=.7)
        assert hit and obj==tagged(code,expected) and .05<p.z<.10,(code,obj and obj.name,p)
    return report


if __name__=="__main__":
    with gzip.open(HERE.parent/"conference-east"/"scope-layers.json.gz","rt") as f:
        data=json.load(f)
    scene,=[s for s in bpy.data.scenes if s.name.startswith("主场景")]
    result=check_canteens(scene,data,cameras="--solo" not in sys.argv)
    print("CANTEENS",json.dumps(result,ensure_ascii=False))

