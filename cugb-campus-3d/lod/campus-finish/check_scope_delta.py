"""Check visible raw mesh vertices of added objects against the agreed display crop.

Usage:
  blender -b --python-exit-code 1 --python check_scope_delta.py -- --base OLD.blend --updated NEW.blend

This is an additional non-mutating comparison; it does not replace verify_scope
or evaluate modifiers, instances or hidden editable construction objects.
"""
import argparse
import json
from pathlib import Path
import sys
import bpy
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from refine_scope_correction import inside

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--base",type=Path,required=True)
    p.add_argument("--updated",type=Path,required=True)
    a=p.parse_args(sys.argv[sys.argv.index("--")+1:])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(str(a.base.resolve()),link=False) as (src,dst):
        old=set(src.objects)
    with bpy.data.libraries.load(str(a.updated.resolve()),link=False) as (src,dst):
        added=set(src.objects)-old
        dst.objects=sorted(added)
    scene=bpy.context.scene
    for obj in dst.objects:
        if obj and not obj.users_collection:
            scene.collection.objects.link(obj)
    bpy.context.view_layer.update()
    bad=[]; meshes=verts=hidden=0
    for obj in dst.objects:
        if obj is None or obj.type!="MESH":
            continue
        if obj.hide_render or obj.hide_viewport:
            hidden+=1
            continue
        meshes+=1
        world=[obj.matrix_world@v.co for v in obj.data.vertices]
        verts+=len(world)
        outside=[q for q in world if not inside(q)]
        if outside:
            bad.append({"object":obj.name,"outside_vertices":len(outside)})
    result={"added_objects":len(added),"visible_meshes":meshes,
            "visible_raw_vertices":verts,"hidden_meshes":hidden,"outside":bad}
    print(json.dumps(result,ensure_ascii=False),flush=True)
    assert not bad,"New visible geometry exceeds the agreed display scope"

if __name__=="__main__":
    main()
