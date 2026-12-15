"""Check the saved room study and optionally compare local official tour metadata."""

from pathlib import Path
import argparse
import json
import math
import sys
import bpy

HERE = Path(__file__).resolve().parent
EXISTING = {81848569, 81848581, 81848582, 81848579, 81848573}
CATALOG = json.loads((HERE / "gym_annex.json").read_text(encoding="utf-8"))


def verify(paths):
    expected = {v["id"]: v for v in CATALOG["views"]}
    assert len(expected) == len(CATALOG["views"]) == 16
    assert len({v["pano_id"] for v in expected.values()}) == 16
    assert len({v["key"] for v in expected.values()}) == 16
    assert EXISTING.isdisjoint(expected)
    if paths.index:
        # Parse public HTML locally; no network access or JPEG files required.
        sys.path.insert(0, str(HERE))
        from download import inventory
        rows = list(inventory("gym", paths.index.read_text(encoding="utf-8")))
        official = {int(i["id"]): i for i in rows}
        assert len(rows) == len(official) == 21
        assert set(official) == EXISTING | set(expected)
        for sid, ref in expected.items():
            assert official[sid]["name"] == ref["name"]
            assert official[sid]["material_id"] == ref["pano_id"]
    assert bpy.data.filepath, "Start Blender with the saved gym-annex.blend file."
    assert len(bpy.data.scenes) == len(expected)
    assert not bpy.data.libraries
    assert not any(i.source == "FILE" and i.filepath for i in bpy.data.images)
    assert not any(f.users and f.filepath not in ("", "<builtin>") for f in bpy.data.fonts)
    assert not bpy.data.actions
    total = 0
    for scene in bpy.data.scenes:
        sid = scene["官方场景 ID"]
        v = expected.pop(sid)
        assert scene.name == v["name"] and scene.unit_settings.system == "METRIC"
        assert len(scene.collection.children) == 1
        root = scene.collection.children[0]
        assert root["全景场景 ID"] == sid and root["全景素材 ID"] == v["pano_id"]
        assert root["官方全景"] == CATALOG["sources"]["tour"]
        assert root["精度说明"] and root["非测绘设定"] and root["全景观察"]
        assert scene.camera and sum(o.type == "CAMERA" for o in scene.objects) == 1
        assert any(o.type == "LIGHT" for o in scene.objects)
        assert sum(o.type == "MESH" for o in scene.objects) > 10
        assert all(o.animation_data is None for o in scene.objects)
        tris = sum(len(o.data.polygons) for o in scene.objects if o.type == "MESH")
        total += tris
        print(f"{sid} {scene.name}: {len(scene.objects)} objects, {tris} mesh polygons")
    assert not expected
    for mesh in bpy.data.meshes:
        assert mesh.vertices and mesh.polygons and mesh.materials[:], mesh.name
        assert all(math.isfinite(k) for v in mesh.vertices for k in v.co), mesh.name
        assert not mesh.validate(verbose=True), mesh.name
    print(f"Verified {len(bpy.data.scenes)} viewpoints, {len(bpy.data.objects)} objects, "
          f"{len(bpy.data.meshes)} shared/unique mesh blocks, {len(bpy.data.materials)} materials; "
          f"{total} polygons by placement before modifiers.")
    if paths.index:
        print("All 21 official tour scene IDs accounted for: 16 here + 5 existing.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--index", type=Path, help="Optional local HTML from https://www.cugb.edu.cn/pano/tyg/")
    verify(parser.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []))
