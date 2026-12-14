#!/usr/bin/env python3
"""Archive the public CUGB tour cubefaces without resampling (requires Pillow)."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import io
import json
from pathlib import Path
import re
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urljoin, urlsplit
from urllib.request import urlopen
from xml.etree import ElementTree

TOURS = {"campus": "https://www.cugb.edu.cn/pano/qjxy/b/",
         "gym": "https://www.cugb.edu.cn/pano/tyg/"}
FACES = "frblud"

def get(url):
    if urlsplit(url).hostname != "www.cugb.edu.cn":
        raise ValueError(f"Unexpected host: {url}")
    for attempt in range(2):
        try:
            with urlopen(url, timeout=22) as response:
                return response.read()
        except HTTPError as e:
            if e.code < 500 or attempt: raise
        except (URLError, TimeoutError):
            if attempt: raise
        time.sleep(1)

def extract(text, prefix):
    return json.JSONDecoder().raw_decode(text.split(prefix, 1)[1].lstrip())[0]

def asset(base, path):
    path = re.sub(r"^%\$cdnDomain\d+%", "", path)
    if not re.fullmatch(r"/resource/prod/[\w/%.-]+", path) or ".." in path:
        raise ValueError(f"Unexpected asset path: {path}")
    return urljoin(base, "assets" + path)

def inventory(tour, text):
    base=TOURS[tour]
    if tour=="campus":
        d=extract(text, "var jsonData=")
        for s in d["scenes"]:
            if s["type"]!=1: continue
            yield {"id":s["id"],"name":s["name"],"material_id":s["materialId"],
                   "faces":asset(base,s["path"]+"/imgs/mobile_%s.jpg")}
    else:
        state=extract(text,"window.__INITIAL_STATE__ =")
        config=state["data"]["product"]["config"]["scenes"]
        names={int(s["id"]):s["name"] for s in config}
        for s in ElementTree.fromstring(state["xml"]).findall("scene"):
            sid=int(s.attrib["scene_id"])
            direct=next(c["url"] for c in (e.attrib for e in s.findall("image/cube")) if "mobile_" in c["url"])
            levels=[(int(e.attrib["tiledimagewidth"]), e.find("cube").attrib["url"]) for e in s.findall("image/level")]
            size,template=max(levels)
            yield {"id":sid,"name":names[sid],"material_id":int(s.attrib["pano_id"]),
                   "faces":asset(base,direct),"tile_size":512,"face_size":size,"tile":asset(base,template)}

def capture(params):
    root,s,face,tiles=params
    from PIL import Image
    directory=root/str(s["id"]);directory.mkdir(parents=True,exist_ok=True)
    path=directory/(face+(".png" if tiles else ".jpg"))
    if path.exists():
        with Image.open(path) as img: img.verify()
    elif tiles:
        size=s["face_size"]; step=s["tile_size"]
        image=Image.new("RGB",(size,size))
        for row,y in enumerate(range(0,size,step),1):
            for col,x in enumerate(range(0,size,step),1):
                url=s["tile"].replace("%s",face).replace("%v",str(row)).replace("%h",str(col))
                with Image.open(io.BytesIO(get(url))) as part:
                    expected=(min(step,size-x),min(step,size-y))
                    if part.size!=expected: raise ValueError(f"Tile size {part.size} != {expected}: {url}")
                    image.paste(part,(x,y))
        tmp=path.with_suffix(".partial"); image.save(tmp,format="PNG");tmp.replace(path)
    else:
        url=s["faces"].replace("%s",face)
        data=get(url)
        with Image.open(io.BytesIO(data)) as im:
            if im.format!="JPEG" or im.width!=im.height: raise ValueError(f"Not a square JPEG: {url}")
            im.verify()
        tmp=path.with_suffix(".partial");tmp.write_bytes(data);tmp.replace(path)
    with Image.open(path) as im:
        side=im.width
        if im.height!=side or (tiles and side!=s["face_size"]): raise ValueError(f"Wrong size: {path}")
    return {"scene":s["id"],"face":face,"side_px":side,"bytes":path.stat().st_size,
            "file":str(path.relative_to(root)),"sha256":hashlib.sha256(path.read_bytes()).hexdigest()}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("tour",choices=TOURS)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--index",type=Path,help="optional local copy of the official HTML")
    g=p.add_mutually_exclusive_group(required=True)
    g.add_argument("--list",action="store_true")
    g.add_argument("--ids",nargs="+",type=int)
    g.add_argument("--all",action="store_true")
    p.add_argument("--native-tiles",action="store_true",help="stitch highest advertised gym tiles, losslessly")
    p.add_argument("--workers",type=int,default=4,choices=range(1,7))
    a=p.parse_args()
    text=a.index.read_text(encoding="utf-8") if a.index else get(TOURS[a.tour]).decode()
    scenes=list(inventory(a.tour,text))
    if a.list:
        for s in scenes: print(s["id"],s["name"])
        return
    chosen=[s for s in scenes if a.all or s["id"] in a.ids]
    if a.ids and set(a.ids)!={s["id"] for s in chosen}: p.error("unknown scene ID")
    if a.native_tiles and a.tour!="gym": p.error("the campus player advertises complete JPEG cube faces")
    a.out.mkdir(parents=True,exist_ok=True)
    jobs=[(a.out,s,f,a.native_tiles) for s in chosen for f in FACES]
    with ThreadPoolExecutor(a.workers) as pool:
        result=list(pool.map(capture,jobs))
    for s in chosen:
        if len({r["side_px"] for r in result if r["scene"]==s["id"]})!=1:
            raise ValueError(f"Face dimension mismatch for {s['id']}")
    suffix="tiles" if a.native_tiles else "jpeg"
    name=f"manifest-{suffix}-"+("all" if a.all else "-".join(map(str,a.ids)))+".json"
    (a.out/name).write_text(json.dumps(
        {"tour":TOURS[a.tour],"format":suffix,"scenes":chosen,"faces":result},
        indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    print(f"{a.tour}: {len(chosen)} complete scenes, {len(result)} verified faces in {a.out}")

if __name__=="__main__":
    main()
