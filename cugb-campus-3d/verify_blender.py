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
codes={o.get("档案编号") for o in buildings}
assert len(codes)==expected and None not in codes
dorm=next(o for o in buildings if o["地图ID"]=="w299166889")
assert dorm["档案编号"]=="B021"
assert math.isclose(dorm["高度 m"],49.95,abs_tol=.001) and dorm["高度来源"]=="校方公开建筑高度"
assert sum(o.get("校方参考链接") is not None for o in buildings)>=12
assert bpy.data.objects.get("东门 · 弧形石柱列（校方照片示意）")
assert len(bpy.data.collections["08 · 逐栋编号（可切换显示）"].objects)==114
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
    "building_codes_unique":len(codes),"school_17_height_m":dorm["高度 m"],
    "textures_required":False,"blender_version":bpy.app.version_string
},ensure_ascii=False,indent=2))
