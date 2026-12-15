"""Generate a clone-and-open offline atlas and a reusable building index."""
import argparse
import csv
import gzip
import json
from pathlib import Path
from building_index import building_codes

ROOT=Path(__file__).resolve().parent

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--layers",type=Path,default=ROOT/"model/campus-layers.json.gz")
    p.add_argument("--out",type=Path,default=ROOT/"atlas")
    a=p.parse_args()
    op=gzip.open if a.layers.suffix==".gz" else open
    with op(a.layers,"rt",encoding="utf-8") as f:
        data=json.load(f)
    rows=[]; codes=building_codes(data)
    for i,c in sorted(codes.items(),key=lambda x:x[1]):
        b=data["buildings"][i]; x,y=zip(*b["polygon"][0])
        d={k:b.get(k) for k in ("name","key","campus","kind","height","height_source","levels",
                                   "source","area","polygon","location")}
        d["levels_label"]=b.get("landmarks",{}).get("levels_label","")
        d["reference"]=b.get("landmarks",{}).get("source","")
        d["facade_note"]=b.get("landmarks",{}).get("note","")
        d.update(id=c,size_x=round(max(x)-min(x),1),size_y=round(max(y)-min(y),1))
        rows.append(d)
    assert len({b["id"] for b in rows})==len(rows)
    a.out.mkdir(parents=True,exist_ok=True)
    fields=("id","name","key","campus","kind","height","height_source","levels",
            "source","area","size_x","size_y","levels_label","reference","facade_note")
    with (a.out/"building-index.csv").open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f,fieldnames=fields,extrasaction="ignore")
        w.writeheader(); w.writerows(rows)
    c={k:data[k] for k in ("campus","context","road_surfaces","area_surfaces","summary")}
    c["buildings"]=rows
    pack=json.dumps(c,ensure_ascii=False,separators=(",",":")).replace("<","\\u003c")
    html=(ROOT/"atlas-template.html").read_text()
    assert html.count("__ATLAS_DATA__")==1
    (a.out/"cugb-building-atlas.html").write_text(html.replace("__ATLAS_DATA__",pack))
    print(f"校区: {sum(b['campus'] for b in rows)}，近邻: {sum(not b['campus'] for b in rows)}")
if __name__=="__main__":
    main()
