"""Real selected B026 complete previous groups; apply and reopen."""
import bpy,sys,hashlib,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent));sys.path.insert(1,sys.argv[-1])
import refine_dorm15_north_outer081 as r
a=sys.argv[sys.argv.index("--")+1:]
def sig(scene):
    return {o.name:hashlib.sha256(repr((o.hide_render,o.hide_viewport,o.hide_get(),tuple(o.location),o.rotation_mode,tuple(o.rotation_euler),tuple(o.rotation_quaternion),tuple(o.scale),tuple(tuple(row)for row in o.matrix_parent_inverse),o.parent.name if o.parent else None,[tuple(v.co)for v in o.data.vertices],[tuple(p.vertices)for p in o.data.polygons],[p.material_index for p in o.data.polygons],[m.name if m else None for m in o.data.materials],[(p.name,p.type)for p in o.modifiers])).encode()).hexdigest() for o in scene.objects if o.type=="MESH" and not o.get(r.TAG)}
scene=bpy.context.scene
if a[0]=="append":
    bpy.ops.object.select_all(action="SELECT");bpy.ops.object.delete(use_global=False)
    with bpy.data.libraries.load(a[1],link=False) as (src,dst):
        dst.objects=[o for o in src.objects if any(n in o for n in ("B026","w346765171","学15"))]
        dst.collections=[c for c in src.collections if c.startswith("B026")]
    for c in dst.collections:
        if c and c.name not in scene.collection.children:scene.collection.children.link(c)
    for o in dst.objects:
        if o and o.name not in scene.objects:scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=a[2],compress=True)
elif a[0]=="apply":
    before=sig(scene);old=[r.old_east(scene),r.old_east_more(scene),r.old_court(scene)];result=r.apply(scene)
    assert sig(scene)==before and [r.old_east(scene),r.old_east_more(scene),r.old_court(scene)]==old
    print("PASS",len(before),json.dumps(result,ensure_ascii=False),flush=True)
    Path(a[1]+".json").write_text(json.dumps(before,ensure_ascii=False));bpy.ops.wm.save_as_mainfile(filepath=a[1],compress=True)
elif a[0]=="reopen":
    before=json.loads(Path(a[1]+".json").read_text());assert sig(scene)==before
    print("REOPEN PASS",len(before),json.dumps(r.check(scene),ensure_ascii=False),flush=True)
else:raise RuntimeError(a)
