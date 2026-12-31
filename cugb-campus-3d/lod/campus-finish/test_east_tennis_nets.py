"""Run against the published integrated file, optionally save to a separate
candidate and reopen via this same script; never overwrite source.
"""
import bpy,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
# standalone test scripts can live next to sources or load a module from the
# canonical repository checkout with an explicit sys.path.
from refine_east_tennis import LABEL,check_east_tennis
from refine_east_tennis_nets import COL,apply_east_tennis_nets,check_east_tennis_nets
scene,=[s for s in bpy.data.scenes if LABEL in s.objects]
old_mesh=scene.objects[LABEL].data
before=tuple(tuple(v.co) for v in old_mesh.vertices),tuple(tuple(p.vertices) for p in old_mesh.polygons),tuple(p.material_index for p in old_mesh.polygons)
old=check_east_tennis(scene); scenes=len(bpy.data.scenes); assert scenes==22
if not bpy.data.collections.get(COL):apply_east_tennis_nets(scene)
bpy.context.view_layer.update()
res=check_east_tennis_nets(scene)
after=tuple(tuple(v.co) for v in old_mesh.vertices),tuple(tuple(p.vertices) for p in old_mesh.polygons),tuple(p.material_index for p in old_mesh.polygons)
assert before==after and old==check_east_tennis(scene) and len(bpy.data.scenes)==scenes
print("TENNIS_NETS PASS "+json.dumps(res,ensure_ascii=False,sort_keys=True))
if "--" in sys.argv:
    output=Path(sys.argv[sys.argv.index("--")+1]).resolve()
    assert output!=Path(bpy.data.filepath).resolve() and not output.exists()
    bpy.ops.wm.save_as_mainfile(filepath=str(output),compress=True)
