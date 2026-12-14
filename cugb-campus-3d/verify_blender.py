"""Validate the generated native Blender source and cross-platform GLB."""
import gzip
import json
import math
from pathlib import Path
import struct

import bpy

ROOT=Path(__file__).resolve().parent
MODEL=ROOT/"model"

with gzip.open(MODEL/"campus-layers.json.gz","rt",encoding="utf-8") as f:
    src=json.load(f)
bpy.ops.wm.open_mainfile(filepath=str(MODEL/"cugb-xueyuan.blend"))
scene=bpy.context.scene
buildings=[o for o in scene.objects if o.type=="MESH" and o.get("地图ID")]
expected=src["summary"]["campus_building_objects"]+src["summary"]["context_building_objects"]
assert len(buildings)==expected,(len(buildings),expected)
assert sum(bool(o["校区边界内"]) for o in buildings)==src["summary"]["campus_building_objects"]
assert scene.unit_settings.system=="METRIC"
assert all(o.data.polygons and o.get("高度来源") and
           all(math.isfinite(v.co.length) for v in o.data.vertices) for o in buildings)
assert len([o for o in scene.objects if o.type=="CAMERA"])==2
collection=bpy.data.collections["CUGB · 学院路主校区"]
assert len([o for o in collection.all_objects if o.type=="MESH"])>len(buildings)
b= (MODEL/"cugb-xueyuan.glb").read_bytes()
magic, version,total=struct.unpack_from("<4sII",b)
assert (magic,version,total)==(b"glTF",2,len(b))
length, kind=struct.unpack_from("<I4s",b,12)
assert kind==b"JSON"
j=json.loads(b[20:20+length])
assert j["asset"]["version"]=="2.0"
assert sum(bool(o.get("extras",{}).get("地图ID")) for o in j["nodes"])==expected
assert not j.get("images"),"Model must not depend on external textures"
assert j["buffers"][0].get("uri") is None
print(json.dumps({
    "verified_building_objects":len(buildings),
    "verified_campus_buildings":src["summary"]["campus_building_objects"],
    "geometry_nodes_in_glb":sum("mesh" in o for o in j["nodes"]),
    "textures_required":False,"blender_version":bpy.app.version_string
},ensure_ascii=False,indent=2))
