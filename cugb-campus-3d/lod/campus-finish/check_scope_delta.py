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
from refine_b013_west_roof_blocks import Q0,U,N,ROOF_Z,TAG
B013_WEST_ROOF_NAMES={f'B013西屋面 · {i:02d}{suffix}' for i in (1,2,3) for suffix in ('浅灰外体','浅色盖')}|{'B013西屋面 · 北端浅色低沿','B013西屋面 · 西侧浅色低沿'}
def explicit_b013_west_roof_child(obj,world):
    # Owner authorized only the isolated B013 building exception, not its exterior land.
    # This supplemental raw-scope gate therefore permits exactly these 8 roof-attached
    # pieces, entirely on the documented west wing, never neighboring ground or other buildings.
    if not (obj.name in B013_WEST_ROOF_NAMES and obj.get(TAG) and obj.parent and
            obj.parent.get('档案编号')=='B013' and obj.parent.get('地图ID')=='w244249223'):
        return False
    return all(-.001<=(q-Q0).dot(U)<=18.201 and -.001<=(q-Q0).dot(N)<=10.441
               and ROOF_Z-.016<=q.z<=ROOF_Z+1.051 for q in world)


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
    bad=[]; allowed_b013=[]; meshes=verts=hidden=0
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
        if outside and explicit_b013_west_roof_child(obj,world):
            allowed_b013.append({"object":obj.name,"raw_outside_vertices":len(outside)})
        elif outside:
            bad.append({"object":obj.name,"outside_vertices":len(outside)})
    result={"added_objects":len(added),"visible_meshes":meshes,
            "visible_raw_vertices":verts,"hidden_meshes":hidden,"outside":bad,
            "explicit_B013_roof_exception":allowed_b013}
    print(json.dumps(result,ensure_ascii=False),flush=True)
    assert not bad,"New visible geometry exceeds the agreed display scope"

if __name__=="__main__":
    main()
