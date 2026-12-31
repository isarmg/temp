"""Actual Blender local fixture and round-trip test, or apply to baseline via --full."""
import json
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import bpy
import refine_b036_roof_cover as patch

def fixture():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    verts=[(x,y,z) for z in (0.0,15.64) for x,y in patch.POLY]
    n=len(patch.POLY);faces=[tuple(range(n)),tuple(range(n,n*2))]
    for i in range(n):
        j=(i+1)%n;faces.append((i,j,j+n,i+n))
    m=bpy.data.meshes.new("Synthetic exact B036 shell");m.from_pydata(verts,[],faces);m.update()
    o=bpy.data.objects.new("Synthetic exact B036 shell",m);s.collection.objects.link(o)
    o["档案编号"]="B036";o["地图ID"]="w627109330"
    return s

if __name__=="__main__":
    args=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    if "--full" in args:scene=bpy.context.scene
    else:scene=fixture()
    patch.apply(scene);print("B036-ROOF-APPLIED",json.dumps(patch.check(scene)))
    if "--out" in args:
        out=args[args.index("--out")+1]
        bpy.ops.wm.save_as_mainfile(filepath=out)
        bpy.ops.wm.open_mainfile(filepath=out)
        print("B036-ROOF-REOPENED",json.dumps(patch.check(bpy.context.scene)))
