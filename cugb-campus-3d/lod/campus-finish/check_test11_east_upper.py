"""Apply or validate the B025 east upper patch with the actual Blender assembly."""
import math
from pathlib import Path
import sys
import bmesh
import bpy

sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_test11_east_upper import COL, MASK, apply_test11_east, frame, lower_bays

def check(scene):
    f=frame(scene); root=f.root
    old,=[o for o in root.children if o.name.endswith("示意门窗")]
    bays,z0,z1=lower_bays(scene,f)
    had=bpy.data.collections.get(COL) is not None
    def rays(spec,start=2.7):
        bpy.context.view_layer.update()
        graph=bpy.context.evaluated_depsgraph_get()
        results=[]
        for s,z in spec:
            hit,p,_,_,obj,_=scene.ray_cast(graph, f.world(s,start,z), -f.n, distance=start+.52)
            assert hit, (s,z)
            results.append((obj.name,round(f.coords(p)[1],5)))
        return results
    fixed=[(s,z) for s in (2.6,6.8,9.2,12.5,14.1,20.2,24.3,30.5) for z in (1.7,5.10,7.65)]
    fixed += [(s,z)for s in (18.4,22.2,25.9,28.5,32.3)for z in (10.88,14.9,17.55)]
    unchanged=rays(fixed)
    assert all(not name.startswith("B025 · 东南上墙 · ") for name,_ in unchanged)
    sig=lambda o:(tuple(v for row in o.matrix_world for v in row),o.hide_render,o.hide_viewport)
    before={o.name:sig(o) for o in scene.objects}
    result=apply_test11_east(scene)
    assert 10<len(result.objects)<32 and len(scene.objects)==len(before)+(0 if had else len(result.objects))
    assert apply_test11_east(scene)==result
    assert rays(fixed)==unchanged
    for name,val in before.items():
        assert sig(scene.objects[name])==val,name
    win=[]
    sill=[]
    for l,h in bays:
        win.extend((l+(h-l)*q,z) for q in (.14,.48,.82) for z in (z0+.47,z0+1.30))
        sill.extend([(l+(h-l)*.28,z0-.042),(l+(h-l)*.70,z0-.042)])
    blank=[(s,z)for s in (.66,1.35,2.10,3.36,4.41)for z in (9.76,10.92,11.4)]
    eave=[(.39,12.44),(2.1,12.34),(4.35,12.44)]
    for probes,names,dmin,dmax in (
        (win,("玻璃分扇","玻璃上亮"),.05,.10),
        (sill,("石台",),.24,.29),
        (blank,("米白墙",),.18,.21),
        (eave,("上缘",),.60,.7)):
        for spec,(name,d) in zip(probes,rays(probes,.84)):
            assert name.startswith("B025 · 东南上墙 · ") and any(x in name for x in names) and dmin<d<dmax,(spec,name,d)
    bpy.context.view_layer.update()
    mask=old.modifiers.get(MASK)
    assert mask and mask.invert_vertex_group and mask.show_viewport
    def evaluated_quads():
        bpy.context.view_layer.update()
        return len(old.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.polygons)
    remaining=evaluated_quads()
    try:
        mask.show_viewport=False
        before_our_mask=evaluated_quads()  # Preserve the prior entry omissions.
    finally:
        mask.show_viewport=True
        bpy.context.view_layer.update()
    assert remaining==before_our_mask-4, (remaining,before_our_mask)
    for obj in result.objects:
        assert obj.parent==root and obj.type=="MESH"
        bm=bmesh.new()
        try:
            bm.from_mesh(obj.data)
            assert all(e.is_manifold for e in bm.edges),obj.name
            assert bm.calc_volume(signed=True)>0,obj.name
        finally:
            bm.free()
    print("B025 east upper PASS", "SAVED" if had else "APPLIED", len(result.objects),
          "editable parts;",len(win),"glass,",len(sill),"sill,",len(blank),"blank,",len(eave),"eave,",
          len(fixed),"unchanged rays; four old quads reversibly masked; row",round(z0,3),round(z1,3),flush=True)

if __name__=="__main__":
    scene=bpy.context.scene
    opts=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    if opts==["verify"]:
        assert COL in {c.name for c in scene.collection.children_recursive}, "Published B025 upper façade missing"
    check(scene)
    if opts and opts!=["verify"]:
        assert len(opts)==2 and opts[0]=="--save","expected -- --save /absolute/path to a new Blender file"
        path=Path(opts[1]).resolve()
        assert path.suffix==".blend" and path!=Path(bpy.data.filepath).resolve() and not path.exists()
        bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
