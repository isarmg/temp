"""Verify the B024 west end, existing southern details, and access at grade."""
import sys
from pathlib import Path
import bmesh
import bpy
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_dorm9_west import BAYS, COL, ROWS, STEPS, apply_dorm9_west, frame

def check(scene):
    f=frame(scene);root=f.root
    had=bpy.data.collections.get(COL) is not None
    def graph():
        bpy.context.view_layer.update()
        return bpy.context.evaluated_depsgraph_get()
    def ray(dg,origin,direction,length):
        ok,p,_,_,obj,_=scene.ray_cast(dg,origin,direction,distance=length)
        assert ok,(origin[:],direction[:])
        return obj.name,p
    def west(spec,max_d=2.98):
        dg=graph();out=[]
        for s,z in spec:
            name,p=ray(dg,f.point(s,max_d,z),-f.n,max_d+.30)
            out.append((name,round(f.project(p)[1],5)))
        return out
    a=Vector((51.05,129.634,0));b=Vector((111.681,131.362,0))
    u=(b-a).normalized();n=Vector((u.y,-u.x,0))
    def old_controls():
        dg=graph()
        south=[]
        for s in (2.4,6.8,15.5,24.75,35.3,46.2,56.4):
            for z in (1.92,4.58,7.75,10.6,12.88):
                origin=a+s*u+n*1.27+Vector((0,0,z))
                name,p=ray(dg,origin,-n,1.77)
                south.append((name,round((p-a).dot(n),5)))
        roof=[]
        roof_points=((53.,132.),(54.,142.),(80.,138.),(103.,141.))
        # The later dated-image roof is a real intended addition, not a
        # regression of the old west entry. Verify that these exact legacy
        # positions now see the new roof, then isolate only that collection
        # and repeat all original shell assertions unchanged.
        new=bpy.data.collections.get("B024 · 学9楼红色四坡屋顶")
        if new:
            from refine_dorm9_hip_roof import check as check_hip
            check_hip(scene)
            for x,y in roof_points:
                name,p=ray(dg,Vector((x,y,21)),Vector((0,0,-1)),12)
                assert name in new.objects and p.z>13.12,(name,p[:])
        saved=[] if not new else [(o,o.hide_viewport) for o in new.objects]
        try:
            for o,_ in saved:o.hide_viewport=True
            dg=graph()
            for x,y in roof_points:
                name,p=ray(dg,Vector((x,y,21)),Vector((0,0,-1)),12)
                assert name==root.name and abs(p.z-13.12)<.003,(name,p[:])
                roof.append((name,round(p.z,4)))
        finally:
            for o,flag in saved:o.hide_viewport=flag
            graph()
        return south+roof
    # West points above the vestibule cannot hit a fabricated third row of slots.
    blank=[(s,z)for s in (10.74,11.62,13.18,14.23)for z in (4.82,7.83,10.80)]
    untouched=old_controls()
    original_blank=west(blank,1.25)
    assert all(n==root.name and abs(d)<.002 for n,d in original_blank),original_blank
    glass=[(a+(b-a)*q,z0+k)for a,b in BAYS for q in (.25,.73) for z0 in ROWS for k in (.42,1.25)]
    porch=[(s,z) for s in (1.40,2.55,3.80,4.91,6.25) for z in (1.37,2.55)]
    if not had:
        assert all(n==root.name and abs(d)<.002 for n,d in west(glass,1.12)),west(glass,1.12)
    sig=lambda o:(tuple(v for r in o.matrix_world for v in r),o.hide_render,o.hide_viewport,
                  o.parent.name if o.parent else None)
    old={o.name:sig(o)for o in scene.objects}
    parts=apply_dorm9_west(scene)
    assert 20<len(parts.objects)<65 and len(scene.objects)==len(old)+(0 if had else len(parts.objects))
    assert apply_dorm9_west(scene)==parts
    assert west(blank,1.25)==original_blank
    assert old_controls()==untouched
    for name,v in old.items():
        assert sig(scene.objects[name])==v,name
    for checks,tag,dmin,dmax,start in ((glass,"窄窗浅青玻璃",.085,.11,1.12),
            (porch,"门斗正面可见玻璃",1.70,1.73,2.93)):
        for index,(name,depth)in enumerate(west(checks,start)):
            assert name.startswith("B024 · 西端 · ") and tag in name and dmin<depth<dmax,(index,name,depth)

    dg=graph()
    step_count=0
    for d0,d1,z in STEPS:
        for s in (.97,2.26,4.1,5.88,6.96):
            name,p=ray(dg,f.point(s,(d0+d1)/2,2.63),Vector((0,0,-1)),3)
            assert "三级实体踏步" in name and abs(p.z-z)<.003,(name,p[:],z)
            step_count+=1
    ground_count=0
    for s in (1.14,2.93,4.79,6.14,6.92):
        name,p=ray(dg,f.point(s,2.92,1),Vector((0,0,-1)),1.5)
        # Later evidence-backed west connector covers exactly these five
        # former bare-ground probes. Require the actual new mesh at its
        # new datum, retain the original assertion for historical builds.
        if bpy.data.collections.get("学9／学15西侧 · 实景灰石通道"):
            assert name=="学9西门 · 暖灰石砖短接" and abs(p.z-.080)<.005,(name,p[:])
        else:
            assert name=="OSM 校园地表" and abs(p.z+.02)<.005,(name,p[:])
        ground_count+=1
    for obj in parts.objects:
        assert obj.parent==root and obj.type=="MESH" and len(obj.data.vertices)>0
        if obj.name.endswith("外机圆腹"): # a dark, flat intake face
            assert len(obj.data.polygons)==3
            continue
        bm=bmesh.new()
        try:
            bm.from_mesh(obj.data)
            assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0,obj.name
        finally:
            bm.free()
    print("B024 west PASS", "SAVED" if had else "APPLIED", len(parts.objects),"editable parts;",
          len(glass),"window;", len(porch),"vestibule;",
          step_count,"step;",ground_count,"grade;",len(blank),"retained plain;",len(untouched),
          "southern/roof rays",flush=True)

if __name__=="__main__":
    scene=bpy.context.scene
    flags=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    if flags==["verify"]:
        assert COL in {c.name for c in scene.collection.children_recursive}, "Published B024 west geometry missing"
    check(scene)
    if flags and flags!=["verify"]:
        assert len(flags)==2 and flags[0]=="--save"
        target=Path(flags[1]).resolve()
        assert target.suffix==".blend" and not target.exists()
        bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
