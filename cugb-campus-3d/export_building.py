"""Export one or all individually editable buildings from the CUGB Blender model."""
import argparse
import json
from pathlib import Path
import sys
import bpy

ROOT=Path(__file__).resolve().parent

def run():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("ids",nargs="*",help="One or more stable snapshot IDs, e.g. B025 B108")
    p.add_argument("--all",action="store_true",help="Export the 114 individual campus buildings.")
    p.add_argument("--out",type=Path,default=ROOT/"atlas/individual")
    p.add_argument("--keep-position",action="store_true",help="Keep original campus coordinates.")
    a=p.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    by={o.get("档案编号"):o for o in bpy.context.scene.objects if o.get("档案编号")}
    if not by:
        bpy.ops.wm.open_mainfile(filepath=str(ROOT/"model/cugb-xueyuan.blend"))
        by={o.get("档案编号"):o for o in bpy.context.scene.objects if o.get("档案编号")}
    keys=sorted(k for k in by if k.startswith("B")) if a.all else a.ids
    if not keys or any(k not in by for k in keys):
        p.error("Provide valid IDs from atlas/building-index.csv, or --all.")
    a.out.mkdir(parents=True,exist_ok=True)
    result=[]
    for key in keys:
        for ob in bpy.context.selected_objects:ob.select_set(False)
        body=by[key]
        old=body.location.copy()
        try:
            if not a.keep_position:body.location=(0,0,0)
            geometry=[body]+[ob for ob in body.children_recursive if ob.type=="MESH"]
            for o in geometry:o.select_set(True)
            bpy.context.view_layer.objects.active=body
            bpy.context.view_layer.update()
            filepath=a.out/(key+".glb")
            bpy.ops.export_scene.gltf(filepath=str(filepath),export_format="GLB",use_selection=True,export_extras=True)
            result.append({"id":key,"name":body.get("地图名称"),"file":filepath.name,
                           "mesh_parts":len(geometry),"centered":not a.keep_position})
        finally:
            body.location=old
            bpy.context.view_layer.update()
    (a.out/"index.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n")
    print(f"Exported {len(result)} individual buildings.")

if __name__=="__main__":
    run()
