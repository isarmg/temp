"""Select actual B024 mesh family from the supplied full model, preserve old signatures and reopen."""
import bpy,sys,json,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
import refine_dorm9_ne_lower084 as r
def signature(scene):
    return {o.name:hashlib.sha256(repr((o.hide_render,o.hide_viewport,tuple(tuple(row) for row in o.matrix_world),o.parent.name if o.parent else None,[tuple(v.co) for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons],[p.material_index for p in o.data.polygons],[m.name if m else None for m in o.data.materials],[(p.name,p.type) for p in o.modifiers])).encode()).hexdigest() for o in scene.objects if o.type=="MESH" and not o.get(r.TAG)}
a=sys.argv[sys.argv.index("--")+1:]
if a[0]=="append":
    scene=bpy.context.scene
    bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
    with bpy.data.libraries.load(a[1],link=False) as (src,dst):
        wanted=[n for n in src.objects if ('学9' in n or 'B024' in n or 'w312370921' in n)]
        dst.objects=wanted
    for o in dst.objects:
        if o and o.name not in scene.objects:scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    old=signature(scene);assert len(old)>=60
    result=r.apply(scene);assert old==signature(scene)
    print("ACTUAL SOURCE FIXTURE",len(wanted),"old mesh signatures",len(old))
    print("PASS",json.dumps(result,ensure_ascii=False))
    assert r.check(scene)==result
    Path(a[2]+".json").write_text(json.dumps(old,ensure_ascii=False))
    bpy.ops.wm.save_as_mainfile(filepath=a[2],compress=True)
elif a[0]=="reopen":
    scene=bpy.context.scene;old=json.loads(Path(a[1]+".json").read_text());assert signature(scene)==old
    print("REOPEN PASS",len(old),"unchanged old mesh signatures",json.dumps(r.check(scene),ensure_ascii=False))
else:raise RuntimeError(a)
