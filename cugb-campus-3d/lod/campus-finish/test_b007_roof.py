"""Blender synthetic fixture and actual release readback for B007 roof."""
import gzip,json,sys
from pathlib import Path
import bpy
from refine_b007_roof import apply_b007_roof,check_b007_roof,CODE,KEY
ARGV=sys.argv[sys.argv.index("--")+1:]
mode, layers_path, *extra=ARGV
with gzip.open(layers_path,"rt",encoding="utf-8") as f: layers=json.load(f)
scene=bpy.context.scene

def synthetic():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    row,=[x for x in layers["buildings"] if x["archive_code"]==CODE and x["key"]==KEY]
    ne,se,sw,nw=row["polygon"][0]
    pts=[sw,se,ne,nw]
    mesh=bpy.data.meshes.new("root");mesh.from_pydata(
        [(x,y,z) for z in (0.,13.29) for x,y in pts],[],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    root=bpy.data.objects.new("fixture B007",mesh);scene.collection.objects.link(root)
    root["档案编号"],root["地图ID"],root["高度 m"]=CODE,KEY,13.25
    return root

if mode=="synthetic":
    synthetic()
elif mode not in ("actual","readback"):
    raise ValueError(mode)
if mode in ("synthetic","actual"):
    # Preserve existing original mesh, links, hierarchies and object visibility.
    prior={o.name:(tuple(o.matrix_world),tuple(o.users_collection),o.parent,o.hide_viewport,o.hide_render,
                   len(o.data.vertices),len(o.data.polygons)) for o in scene.objects if o.type=="MESH"}
    bpy.context.view_layer.update()
    before=prior
    print("APPLY",apply_b007_roof(scene,scene.collection,layers))
    for name,sig in before.items():
        o=scene.objects[name]
        assert (tuple(o.matrix_world),tuple(o.users_collection),o.parent,o.hide_viewport,o.hide_render,
                len(o.data.vertices),len(o.data.polygons))==sig,name
    print("PRESERVED_ORIGINAL_MESHES",len(prior))
    print("CHECK",json.dumps(check_b007_roof(scene,layers)))
    if extra:
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.wm.save_as_mainfile(filepath=str(Path(extra[0]).resolve()),compress=True)
else:
    print("READBACK",json.dumps(check_b007_roof(scene,layers)))
