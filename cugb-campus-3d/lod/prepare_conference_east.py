"""Keep the entire conference centre and the land to its east; no western scenery."""
import argparse
import gzip
import json
import math
from collections import Counter
from pathlib import Path
import sys

from shapely.geometry import LineString, Point, Polygon
from shapely import make_valid

HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
sys.path.insert(0,str(ROOT))
from building_index import building_codes
from prepare import polys,lines,poly_json

CENTRE="w299166909"

def west_line(P):
    """Fit the conference centre's three map points nearest the eastern facade."""
    points=list(P.exterior.coords)[:-1]
    xmax=max(x for x,_ in points)
    A=[(x,y) for x,y in points if x>=xmax-9.0]
    if len(A)<2 or max(y for _,y in A)-min(y for _,y in A)<40:
        raise ValueError("Conference centre's east frontage cannot be isolated")
    mx=sum(x for x,y in A)/len(A);my=sum(y for x,y in A)/len(A)
    slope=sum((y-my)*(x-mx) for x,y in A)/sum((y-my)**2 for _,y in A)
    return slope,mx-slope*my

def poly(d):return Polygon(d[0],d[1:])
def largest(gs):
    return max(polys(gs),key=lambda g:g.area)

def clip_rows(rows,mask,keep_all=False):
    out=[]
    for a in rows:
        shape=make_valid(poly(a["polygon"]))
        remains=shape.intersection(mask)
        for j,p in enumerate(polys(remains)):
            if p.area<.20:continue
            if keep_all and p.area<2.0:continue
            a1=dict(a);a1["polygon"]=poly_json(p)
            if keep_all:
                q=p.representative_point()
                a1["scope_cut_fraction"]=round(p.area/shape.area,5)
                a1["area"]=round(p.area,2)
                a1["location"]=list(q.coords[0])
            out.append(a1)
    return out

def main(a):
    with gzip.open(a.source,"rt",encoding="utf-8") as f:d=json.load(f)
    codes=building_codes(d)
    data=[dict(b,archive_code=codes[i]) for i,b in enumerate(d["buildings"])]
    B=next(x for x in data if x["key"]==CENTRE)
    centre=poly(B["polygon"])
    m,b=west_line(centre)
    # Half-plane to the east, using a deliberately remote rectangular envelope.
    east=Polygon([(m*(-12000)+b,-12000),(12000,-12000),(12000,12000),(m*12000+b,12000)])
    domain=east.union(centre.buffer(.06))
    camp=largest(poly(d["campus"]).intersection(domain))
    context=largest(poly(d["context"]).intersection(domain))
    out=[]
    clipped_side_count=0
    for i in data:
        if i["key"]==CENTRE:
            out.append(i)
            continue
        p=make_valid(poly(i["polygon"]))
        z=largest_piece(p.intersection(east))
        if z is None or z.area<2 or z.area/p.area<.07:continue
        i=dict(i);i["polygon"]=poly_json(z);i["scope_cut_fraction"]=round(z.area/p.area,5)
        i["area"]=round(z.area,2)
        i["location"]=list(z.representative_point().coords[0])
        if i["scope_cut_fraction"]<.999:
            clipped_side_count+=1
        out.append(i)
    marks={r["archive_code"] for r in out}
    if len(marks)!=len(out):raise ValueError("Building IDs not preserved")
    if any(poly(v["polygon"]).difference(east.buffer(.0021)).area>.04 for v in out if v["key"]!=CENTRE):
        raise ValueError("A non-centre building extends west")
    d.update(
        project="中国地质大学（北京）· 国际会议中心及以东",
        campus=poly_json(camp),context=poly_json(context),buildings=out,
        road_surfaces=clip_rows(d["road_surfaces"],east),
        area_surfaces=clip_rows(d["area_surfaces"],east),
        trees=[x for x in d["trees"] if east.covers(Point(x["x"],x["y"]))],
        points=[x for x in d["points"] if east.covers(Point(x["x"],x["y"]))],
        fences=[dict(r,xy=list(li.coords)) for r in d["fences"]
                for li in lines(LineString(r["xy"]).intersection(east)) if li.length>.25],
        scope=dict(centre_id=CENTRE,centre_archive_code=B["archive_code"],boundary_x_at_y_zero_m=round(b,6),
          x_per_y_slope=round(m,9),selection="keep_whole_centre_plus_east_of_its_eastern_frontage_only",
          clipped_other_buildings=clipped_side_count))
    c=[x for x in out if x["campus"]]
    d["summary"].update(campus_building_objects=len(c),context_building_objects=len(out)-len(c),
         named_campus_buildings=sum(bool(x["name"]) for x in c),
         campus_building_height_source=dict(Counter(x["height_source"] for x in c)),
         campus_building_geo_source=dict(Counter(x["source"] for x in c)),
         road_areas=len(d["road_surfaces"]),surface_areas=len(d["area_surfaces"]),
         mapped_trees=len(d["trees"]),poi=len(d["points"]),area_m2=round(camp.area,1))
    a.out.parent.mkdir(parents=True,exist_ok=True)
    a.out.write_bytes(gzip.compress((json.dumps(d,ensure_ascii=False,separators=(",",":"))+"\n").encode(),compresslevel=9,mtime=0))
    summary=dict(scope=d["scope"],summary=d["summary"])
    a.out.with_name("scope-summary.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2)+"\n")
    print(json.dumps(summary,ensure_ascii=False,indent=2))

def largest_piece(g):
    return max(polys(g),key=lambda p:p.area,default=None)
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source",type=Path,default=ROOT/"model/campus-layers.json.gz")
    p.add_argument("--out",type=Path,default=HERE/"conference-east"/"scope-layers.json.gz")
    main(p.parse_args())
