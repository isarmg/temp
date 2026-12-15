"""Normalize the university's public current AI/PDF to reversible Blender contours.

Run with regular Python 3 and Poppler's pdftocairo, not inside Blender.
Optionally provide an already downloaded official AI as the only argument.
"""
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
from urllib.request import urlopen
from xml.etree import ElementTree as ET

SOURCE = "https://cms.cugb.edu.cn/vis/upload/resources/file/xhgf/12.ai"
SHA256 = "d9067b95c7a862d1fe5f1b4817920ffe4a987d3e3e684053c017060662094031"
# Actual emblem bounds within the A4 source page (page points, +y down).
LEFT, RIGHT, BOTTOM, TOP = 309.121094, 536.700, 413.880, 180.820
CX, CY = (LEFT+RIGHT)/2, (TOP+BOTTOM)/2
WIDTH = RIGHT-LEFT

def main():
    raw = Path(sys.argv[1]).read_bytes() if len(sys.argv)>1 else urlopen(SOURCE,timeout=60).read()
    if hashlib.sha256(raw).hexdigest()!=SHA256:
        raise ValueError("Official school artwork changed; inspect before using")
    with TemporaryDirectory() as temp:
        src=Path(temp)/"original.pdf"; src.write_bytes(raw)
        dest=Path(temp)/"curves.svg"
        subprocess.run(["pdftocairo","-svg",str(src),str(dest)],check=True)
        root=ET.parse(dest).getroot()
    paths=[]
    for path in root.iter("{http://www.w3.org/2000/svg}path"):
        # Our pinned PDF is filled monochrome, with selected solid white details.
        assert path.get("fill-rule")=="nonzero" and path.get("transform") is None
        fill=path.attrib["fill"]
        assert fill in {"rgb(100%, 100%, 100%)","rgb(0%, 30.979919%, 59.216309%)"},fill
        args=iter(re.findall(r"[MLCZ]|[-+]?(?:\d*\.\d+|\d+)",path.attrib["d"]))
        contours=[]
        for command in args:
            if command=="M":
                contours.append([])
            n={"M":1,"L":1,"C":3,"Z":0}[command]
            coords=[(round((float(next(args))-CX)/WIDTH,6),
                     round((CY-float(next(args)))/WIDTH,6)) for _ in range(n)]
            if command!="Z":
                contours[-1].append([command,*coords])
        paths.append([int("100%" in fill),contours])
    assert len(paths)==44 and sum(item[0] for item in paths)==34
    Path(__file__).with_name("cugb-crest-geometry.json").write_text(
        json.dumps({"source":SOURCE,"sha256":SHA256,"paths":paths},separators=(",",":"))+"\n")
if __name__=="__main__":
    main()
