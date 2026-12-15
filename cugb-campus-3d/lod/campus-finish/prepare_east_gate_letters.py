"""Extract just the six Chinese wordmark outlines from CUGB VIS, sheet 17.

Optional provenance tool. Python 3 + Poppler/pdftocairo, not Blender.
    python prepare_east_gate_letters.py [path/to/09.ai]
The campus build uses the saved contours, never downloads the original.
"""
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
from urllib.request import urlopen
from xml.etree import ElementTree as ET

SHEET = "https://bm.cugb.edu.cn/vis/upload/resources/file/xmgf/09.ai"
DIGEST = "af4d60ae7d51ed5c15a401541194a3283fe01654eeb4cbfc447587b9e7ccfe73"
NAME = "中国地质大学"
TICKS = 256  # Poppler's SVG point grid
OUT = Path(__file__).with_name("east-gate-vis.json")


def rings(d):
    """Store (x,y) for M/L and (c1x,c1y,c2x,c2y,x,y) for C. Y goes up."""
    pieces = []
    for cmd, rest in re.findall(r"([A-Za-z])([^A-Za-z]*)", d):
        if cmd == "Z":
            continue
        if cmd == "M":
            pieces.append([])
        coords = [round(float(a)*TICKS*(-1 if i%2 else 1))
                  for i,a in enumerate(rest.replace(",", " ").split())]
        if cmd not in ("M","L","C") or len(coords)!=(6 if cmd=="C" else 2):
            raise ValueError("Unexpected SVG command: "+cmd)
        pieces[-1].append(coords)
    for piece in pieces:
        if piece[-1][-2:]!=piece[0]:
            raise ValueError("Unexpected open outline")
    return pieces


def generate(raw):
    if sha256(raw).hexdigest()!=DIGEST:
        raise ValueError("VIS file changed; review the new sheet before normalizing")
    with TemporaryDirectory() as td:
        pdf = Path(td)/"vis.pdf"
        pdf.write_bytes(raw)
        svg = pdf.with_suffix(".svg")
        subprocess.run(["pdftocairo","-svg",str(pdf),str(svg)],check=True)
        root = ET.parse(svg).getroot()
    chars = []
    for path in root.iter("{http://www.w3.org/2000/svg}path"):
        # Ignore the page header, instructions and folio. Only the six large
        # outlines at x 346–744 pt, y 234–307 pt have these dimensions here.
        d = path.get("d","")
        numbers = [float(x) for x in re.findall(r"[-+]?\d+(?:\.\d+)?",d)]
        x,y = numbers[::2],numbers[1::2]
        if not (x and y and 345 < min(x) < max(x)-35 and max(x)<745
                and 233 < min(y) < max(y)-40 and max(y)<308):
            continue
        if path.get("transform"):
            raise ValueError("Unexpected SVG transform")
        contours = rings(d)
        # Align each outline on the center of its control hull. Keep the one
        # uniform scale shared by all six; do not stretch to fit a rectangle.
        points = [segment for ring in contours for segment in ring]
        origins = []
        for axis in range(2):
            vals = [v for segment in points for v in segment[axis::2]]
            origins.append(round((min(vals)+max(vals))/2))
        for segment in points:
            for i in range(len(segment)):
                segment[i] -= origins[i%2]
        chars.append((min(x),contours))
    glyphs = [paths for _,paths in sorted(chars)]
    if [len(g) for g in glyphs] != [5,8,4,4,1,4]:
        raise ValueError("Unexpected calligraphy contour count")
    return {"source":SHEET,"sha256":DIGEST,"ticks_per_pt":TICKS,
            "glyphs":dict(zip(NAME,glyphs))}


if __name__=="__main__":
    data = Path(sys.argv[1]).read_bytes() if len(sys.argv)>1 else urlopen(SHEET, timeout=60).read()
    OUT.write_text(json.dumps(generate(data),ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf8")
