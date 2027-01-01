import bpy,sys,json,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent));sys.path.insert(1,sys.argv[-1])
import refine_dorm10_north_blank114 as r
a=sys.argv[sys.argv.index("--")+1:]
scene=bpy.context.scene
def sig(scene):
    return {o.name:hashlib.sha256(repr((o.hide_render,o.hide_viewport,tuple(o.location),o.rotation_mode,tuple(o.rotation_euler),tuple(o.rotation_quaternion),tuple(o.scale),tuple(tuple(row)for row in o.matrix_parent_inverse),o.parent.name if o.parent else None,[tuple(v.co)for v in o.data.vertices],[tuple(p.vertices)for p in o.data.polygons],[p.material_index for p in o.data.polygons],[m.name if m else None for m in o.data.materials],[(p.name,p.type)for p in o.modifiers if p.name!=r.MASK],[(g.name,g.index)for g in o.vertex_groups if g.name!=r.MASK])).encode()).hexdigest() for o in scene.objects if o.type=="MESH" and not o.get(r.TAG)}
def old():
    from check_dorm_east import check_dorm_east
    return check_dorm_east(scene)
if a[0]=="apply":
    from refine_dorm10_west_entry import CUTTER
    from refine_dorm10_east113 import COL,P,TAG
    scene.objects[CUTTER].hide_set(True)
    if not bpy.data.collections.get(COL):
        # Ninth selected actual fixture retained named objects but omitted this
        # collection because B015 East group uses a different prefix.
        # Re-link the exact already-appended original thirteen objects only.
        items=[o for o in scene.objects if o.name.startswith(P) and o.get(TAG)]
        assert len(items)==13
        col=bpy.data.collections.new(COL);scene.collection.children.link(col)
        for o in items:col.objects.link(o)
    before=sig(scene);prior=old();report=r.apply(scene);assert sig(scene)==before and old()==prior
    print("PASS",len(before),json.dumps(report,ensure_ascii=False),flush=True)
    Path(a[1]+".json").write_text(json.dumps(before,ensure_ascii=False));bpy.ops.wm.save_as_mainfile(filepath=a[1],compress=True)
elif a[0]=="reopen":
    before=json.loads(Path(a[1]+".json").read_text());assert sig(scene)==before
    report=r.check(scene);prior=old()
    masks=r.selections(scene);mods=[scene.objects[n].modifiers[r.MASK]for n in masks]
    for m in mods:m.show_viewport=False
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();restored=0
    for name in masks:
        o=scene.objects[name];ev=o.evaluated_get(dg).data
        assert len(ev.vertices)==len(o.data.vertices) and len(ev.polygons)==len(o.data.polygons)
        assert all(tuple(v.co)==tuple(w.co)for v,w in zip(ev.vertices,o.data.vertices))
        assert all(tuple(v.vertices)==tuple(w.vertices) and v.material_index==w.material_index for v,w in zip(ev.polygons,o.data.polygons))
        restored+=len(ev.polygons)
    for m in mods:m.show_viewport=True
    bpy.context.view_layer.update()
    assert sig(scene)==before and all(m.show_render and m.show_viewport for m in mods)
    print("REOPEN PASS",len(before),json.dumps(report,ensure_ascii=False),"PRIOR",json.dumps(prior,ensure_ascii=False),"FULL DISABLED-MASK RESTORATION FACES",restored,flush=True)
else:raise RuntimeError(a)
