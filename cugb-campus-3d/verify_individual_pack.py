"""Verify that the offline pack contains correctly numbered, distinct campus buildings."""
import csv
import json
from pathlib import Path
import struct
from zipfile import ZipFile

root=Path(__file__).resolve().parent
with (root/"atlas/building-index.csv").open(encoding="utf-8-sig") as f:
    rows={r["id"]:r for r in csv.DictReader(f) if r["campus"]=="True"}
assert len(rows)==114
with ZipFile(root/"atlas/cugb-individual-buildings.zip") as z:
    assert z.testzip() is None
    index=json.loads(z.read("index.json"))
    assert len(index)==len(rows)
    assert {o["id"] for o in index}==set(rows)
    for entry in index:
        code=entry["id"]
        bytes_=z.read(code+".glb")
        assert struct.unpack_from("<4sII",bytes_)==(b"glTF",2,len(bytes_))
        n,key=struct.unpack_from("<I4s",bytes_,12)
        assert key==b"JSON"
        model=json.loads(bytes_[20:20+n])
        buildings=[o["extras"] for o in model["nodes"] if o.get("extras",{}).get("档案编号")]
        assert len(buildings)==1 and buildings[0]["档案编号"]==code
        assert buildings[0]["地图ID"]==rows[code]["key"]
        assert round(buildings[0]["高度 m"],2)==float(rows[code]["height"])
        if code=="B021":
            assert rows[code]["name"]=="学17楼" and float(rows[code]["height"])==49.95
print("114 independent GLBs are geodata-linked and individually numbered.")
