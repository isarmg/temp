"""Select-append actual B026 from formal release; verify old meshes and masks on reopen."""
import bpy,sys,json,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
import refine_dorm15_east_visible as r
def sig(scene):
    return {o.name:hashlib.sha256(repr((len(o.data.vertices),len(o.data.polygons),[tuple(o.matrix_world@v.co) for v in o.data.vertices],[(tuple(f.vertices),f.material_index) for f in o.data.polygons])).encode()).hexdigest()
        for o in scene.objects if o.type=="MESH" and not o.get(r.TAG)}
args=sys.argv[sys.argv.index("--")+1:]
if args[0]=="append":
    scene=bpy.context.scene
    with bpy.data.libraries.load(args[1], link=False) as (src,dst):
        dst.objects=[name for name in src.objects if "B026" in name or "学15" in name]
    for o in dst.objects:
        if o and o.name not in scene.objects:scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    old=sig(scene); assert len(old)>30
    oldmask=list((m.name,m.type,m.vertex_group,m.invert_vertex_group) for m in scene.objects[r.OLD].modifiers)
    old_groups={g.name:{v.index for v in scene.objects[r.OLD].data.vertices if any(x.group==g.index for x in v.groups)} for g in scene.objects[r.OLD].vertex_groups}
    print("ORIGINAL",len(old),"OLD MASKS",oldmask)
    result=r.apply(scene)
    assert old==sig(scene)
    assert oldmask==list((m.name,m.type,m.vertex_group,m.invert_vertex_group) for m in scene.objects[r.OLD].modifiers if True)
    for g,inds in old_groups.items():
        i=scene.objects[r.OLD].vertex_groups[g].index
        assert inds=={v.index for v in scene.objects[r.OLD].data.vertices if any(x.group==i for x in v.groups)}
    assert len(scene.objects[r.OLD].vertex_groups)==len(old_groups)
    print("ACTUAL FIXTURE VALIDATED",json.dumps(result,ensure_ascii=False))
    Path(args[2]+".json").write_text(json.dumps(old))
    bpy.ops.wm.save_as_mainfile(filepath=args[2],compress=True)
elif args[0]=="reopen":
    scene=bpy.context.scene;old=json.loads(Path(args[1]+".json").read_text())
    assert old==sig(scene)
    print("ACTUAL REOPEN VALIDATED",json.dumps(r.check(scene),ensure_ascii=False),"ORIGINAL",len(old))
else:raise RuntimeError(args)
