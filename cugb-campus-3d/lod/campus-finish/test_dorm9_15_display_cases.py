"""Select-append actual old objects from exact full-scene bounds inventory, then save/reopen."""
import bpy,sys,json,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
import refine_dorm9_15_display_cases as r
def sig(s):
    return {o.name:hashlib.sha256(repr((o.hide_render,o.hide_viewport,tuple(tuple(row) for row in o.matrix_world),[tuple(v.co) for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons],[p.material_index for p in o.data.polygons],[m.name if m else None for m in o.data.materials])).encode()).hexdigest()
        for o in s.objects if o.type=="MESH" and not o.get(r.TAG)}
args=sys.argv[sys.argv.index("--")+1:]
if args[0]=="append":
    scene=bpy.context.scene
    exact={x["name"] for x in json.loads(Path(args[2]).read_text())}
    other={x["name"] for x in json.loads(Path(args[3]).read_text())}
    wanted=exact|other
    with bpy.data.libraries.load(args[1],link=False) as (a,b):
        assert wanted<=set(a.objects),wanted-set(a.objects)
        b.objects=sorted(wanted)
    for o in b.objects:
        if o and o.name not in scene.objects:scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    old=sig(scene);result=r.apply(scene)
    assert old==sig(scene);assert len(old)>=len(wanted)
    print("FIXTURE SOURCE",len(exact),"exact inventory",len(wanted),"union local",len(old),"old mesh signatures")
    print("ACTUAL FIXTURE PASS",json.dumps(result,ensure_ascii=False))
    Path(args[4]+".json").write_text(json.dumps(old))
    bpy.ops.wm.save_as_mainfile(filepath=args[4],compress=True)
elif args[0]=="reopen":
    scene=bpy.context.scene;old=json.loads(Path(args[1]+".json").read_text());assert old==sig(scene)
    print("REOPEN PASS",json.dumps(r.check(scene),ensure_ascii=False),"UNCHANGED",len(old))
else:raise RuntimeError(args)
