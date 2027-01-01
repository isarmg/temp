"""Real previously saved selected old B015/roads/trees/S2B fixture and reopen."""
import bpy,sys,json,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent));sys.path.insert(1,sys.argv[-1])
import refine_dorm10_east_planters113 as r
a=sys.argv[sys.argv.index("--")+1:]
def sig(scene):
    return {o.name:hashlib.sha256(repr((o.hide_render,o.hide_viewport,o.hide_get(),tuple(o.location),o.rotation_mode,tuple(o.rotation_euler),tuple(o.rotation_quaternion),tuple(o.scale),tuple(tuple(row)for row in o.matrix_parent_inverse),o.parent.name if o.parent else None,[tuple(v.co)for v in o.data.vertices],[tuple(p.vertices)for p in o.data.polygons],[p.material_index for p in o.data.polygons],[m.name if m else None for m in o.data.materials],[(p.name,p.type)for p in o.modifiers])).encode()).hexdigest() for o in scene.objects if o.type=="MESH" and not o.get(r.TAG)}
scene=bpy.context.scene
if a[0]=="apply":
    before=sig(scene);result=r.apply(scene);assert sig(scene)==before
    # Actual S2B overlay is included in the fixture and must pass exact identity.
    sat=scene.objects["S2B_50TMK_20260923_0_L2A"];assert r.satellite_overlay(sat)
    tree=r.bvh(sat);hits=sum(len(tree.overlap(r.bvh(o)))for o in scene.collection.children[r.GROUP].objects)
    assert hits
    print("PASS",len(before),"actual nonphysical S2B pairs",hits,json.dumps(result,ensure_ascii=False),flush=True)
    Path(a[1]+".json").write_text(json.dumps(before,ensure_ascii=False))
    bpy.ops.wm.save_as_mainfile(filepath=a[1],compress=True)
elif a[0]=="reopen":
    before=json.loads(Path(a[1]+".json").read_text());assert sig(scene)==before
    print("REOPEN PASS",len(before),json.dumps(r.check(scene),ensure_ascii=False),flush=True)
else:raise RuntimeError(a)
