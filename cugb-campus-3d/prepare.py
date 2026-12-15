"""Build a source-attributed campus layer file from a public OSM bounding-box extract."""
import argparse
from collections import Counter
import json
import math
import re
from pathlib import Path
import xml.etree.ElementTree as ET

from pyproj import Transformer
from shapely.geometry import LineString,Point,Polygon,shape,mapping
from shapely import make_valid
from shapely.ops import polygonize,transform,unary_union

CAMPUS=245164271
BBOX=(116.3341,39.98536,116.34703,39.99199)
SOURCE="https://api.openstreetmap.org/api/0.6/map?bbox="+",".join(map(str,BBOX))
HERE=Path(__file__).resolve().parent
SURFACES={"grass","meadow","flowerbed","basin","water","pond","wood","forest","park","garden",
          "pitch","track","playground","sports_centre","parking","pedestrian","recreation_ground","construction"}
WIDTHS={"motorway":13,"trunk":12,"primary":10,"secondary":8,"tertiary":6,
        "unclassified":5.5,"residential":5,"service":3.8,"living_street":4,
        "cycleway":2.5,"footway":1.8,"path":1.5,"pedestrian":3,"steps":1.8,
        "track":3,"corridor":1.5}
def tags(e):
    return {x.attrib["k"]:x.attrib["v"] for x in e.findall("tag")}

def label(t):
    return t.get("name:zh-Hans") or t.get("name") or t.get("name:zh") or ""

def polys(g):
    g=make_valid(g)
    if g.geom_type=="Polygon":
        yield g
    elif hasattr(g,"geoms"):
        for p in g.geoms:
            yield from polys(p)

def lines(g):
    if g.geom_type=="LineString":
        if g.length>.2:
            yield g
    elif hasattr(g,"geoms"):
        for p in g.geoms:
            yield from lines(p)

def number(text):
    if text is None:
        return None
    m=re.fullmatch(r"\s*(\d+(?:\.\d+)?)\s*(m|ft|')?\s*",str(text))
    if m is None: return None
    v=float(m.group(1))
    return v*(.3048 if m.group(2) in {"ft","'"} else 1)

def height(t, footprint):
    typ=t.get("building",t.get("building:part","yes"))
    h=number(t.get("height"))
    lvl=number(t.get("building:levels"))
    base=number(t.get("min_height"))
    if base is None:
        base=(number(t.get("building:min_level")) or 0)*3.25
    if h and .5<h<130:
        return max(base+.4,h),base,"OSM 标注高度",lvl
    if lvl and 1<=lvl<=35:
        floor=3.15 if typ in {"apartments","dormitory","residential","house"} or re.search(r"^学[一二三四五六七八九十0-9]+楼$",label(t)) else 3.65
        return max(base+.5,lvl*floor+.65),base,"按 OSM 层数换算",lvl
    if typ in {"roof","shed","hut","kiosk","garage","service","toilets","guard_house"}:
        h=3.6
    elif typ in {"house","detached","semidetached_house"}:
        h=7
    elif t.get("leisure") in {"sports_hall","stadium"} or re.search("体育馆|运动馆|游泳",label(t)):
        h=15
    elif re.search("会议中心|酒店",label(t)):
        h=21
    elif re.search("食堂|浴室|礼堂|校史馆",label(t)):
        h=9
    elif footprint<65:
        h=4.2
    elif footprint<230:
        h=7.5
    elif footprint<650:
        h=11.2
    else:
        h=15.2
    return max(base+.5,h),base,"未标注：按用途及占地估算",None

def clean_color(v):
    if isinstance(v,str) and re.fullmatch(r"#[\da-fA-F]{6}",v):
        return v
    return None

def poly_json(p):
    return [
        [[round(x,3),round(y,3)] for x,y in list(r.coords)[:-1]]
        for r in [p.exterior,*p.interiors]
    ]

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--osm",type=Path,default=HERE/"sources/cugb.osm")
    ap.add_argument("--output",type=Path,default=HERE/"model/campus-layers.json")
    ap.add_argument("--overture",type=Path)
    ap.add_argument("--landmarks",type=Path,default=HERE/"landmarks.json")
    args=ap.parse_args()
    root=ET.parse(args.osm).getroot()
    landmarks=json.loads(args.landmarks.read_text()) if args.landmarks.is_file() else {}
    way_e={int(e.get("id")):e for e in root.findall("way")}
    node_e={int(e.get("id")):e for e in root.findall("node")}
    to_utm=Transformer.from_crs(4326,32650,always_xy=True)
    ox,oy=to_utm.transform(116.3406423,39.9886573)
    def local(lon,lat,z=None):
        x,y=to_utm.transform(lon,lat)
        try:
            return x-ox,y-oy
        except TypeError:
            return [v-ox for v in x],[v-oy for v in y]
    nodes={i:local(float(e.get("lon")),float(e.get("lat"))) for i,e in node_e.items()}
    def coords(e):
        refs=[int(n.get("ref")) for n in e.findall("nd")]
        return [nodes[i] for i in refs] if all(i in nodes for i in refs) else []
    boundary=list(polys(Polygon(coords(way_e[CAMPUS]))))[0]
    zone=boundary.buffer(29)
    pad=boundary.buffer(43,join_style="mitre")
    bld,surface,road,tree,poi,boundaries=[],[],[],[],[],[]
    relation_members=set()
    def add_buildings(g,t,key,source="OpenStreetMap"):
        typ=t.get("building",t.get("building:part","yes"))
        if typ in {"no","proposed","construction","demolished","razed"} or t.get("demolished:building"):
            return
        for p in polys(g):
            if p.area<2 or not p.intersects(zone):
                continue
            campus=(p.intersection(boundary).area / p.area > .5)
            if source!="OpenStreetMap" and not campus:
                continue
            h,b,why,level=height(t,p.area)
            if source!="OpenStreetMap":
                why="Overture 标注高度" if number(t.get("height")) else ("按 Overture 层数换算" if number(t.get("building:levels")) else why)
            ref=landmarks.get(key,{})
            if ref.get("height"):
                h=float(ref["height"]);why=ref["height_source"]
            bld.append(dict(key=key,kind=typ,name=label(t),campus=campus,source=source,
                  landmarks=ref, 
                  height=round(h,2),base=round(b,2),height_source=why,levels=level,polygon=poly_json(p),area=round(p.area,2),
                  location=[round(p.representative_point().x,3),round(p.representative_point().y,3)],
                  roof=t.get("roof:shape",""),color=clean_color(t.get("building:colour"))))
    for e in root.findall("relation"):
        t=tags(e)
        if t.get("type")!="multipolygon" or not (t.get("building") or t.get("building:part")):
            continue
        seg={"outer":[],"inner":[]}; members=[]
        for m in e.findall("member"):
            if m.get("type")!="way": continue
            member=int(m.get("ref"))
            if member not in way_e: continue
            xy=coords(way_e[member]); role=m.get("role") or "outer"
            if len(xy)>=2 and role in seg:
                seg[role].append(LineString(xy)); members.append(member)
        exterior=unary_union(list(polygonize(seg["outer"])))
        interior=unary_union(list(polygonize(seg["inner"])))
        if not exterior.is_empty:
            add_buildings(exterior.difference(interior),t,"r"+e.get("id"))
            relation_members.update(members)
    for i,e in way_e.items():
        if i==CAMPUS: continue
        t=tags(e); xy=coords(e)
        if len(xy)<2: continue
        closed=len(xy)>3 and xy[0]==xy[-1]
        if closed and (t.get("building") or t.get("building:part")):
            if i not in relation_members:
                add_buildings(Polygon(xy),t,"w"+str(i))
            continue
        attr=next((t[k] for k in ("leisure","landuse","natural","water","amenity","highway") if t.get(k) in SURFACES),None)
        if closed and attr and (attr!="pedestrian" or t.get("area")=="yes"):
            for p in polys(make_valid(Polygon(xy)).intersection(zone)):
                if p.area>=4:
                    surface.append(dict(key="w"+str(i),name=label(t),kind=attr,polygon=poly_json(p),sport=t.get("sport","")))
            continue
        highway=t.get("highway")
        if highway in WIDTHS and t.get("tunnel") not in {"yes","building_passage"} and (t.get("layer") or "0") not in {"-1","-2","-3"}:
            w=number(t.get("width")) or WIDTHS[highway]
            clip=LineString(xy).intersection(zone)
            for l in lines(clip):
                p=make_valid(l.buffer(min(w,24)/2,cap_style="round",join_style="round")).intersection(pad)
                for one in polys(p):
                    if one.area>.3:
                        road.append(dict(key="w"+str(i),name=label(t),kind=highway,width=round(w,2),polygon=poly_json(one),bridge=t.get("bridge")=="yes"))
        if t.get("natural")=="tree_row":
            l=LineString(xy)
            for a in range(3,int(l.length),8):
                p=l.interpolate(a)
                if boundary.covers(p): tree.append(dict(x=p.x,y=p.y,tag="从 OSM 树列示意分布"))
        if t.get("barrier") in {"fence","wall","hedge"}:
            for l in lines(LineString(xy).intersection(boundary.buffer(2))):
                boundaries.append(dict(kind=t.get("barrier"),xy=[[round(x,3),round(y,3)] for x,y in l.coords]))
    if args.overture and args.overture.is_file():
        seen=[Polygon(item["polygon"][0],item["polygon"][1:]) for item in bld if item["campus"]]
        union=unary_union(seen)
        for f in json.loads(args.overture.read_text())["features"]:
            p=make_valid(transform(local,shape(f["geometry"])))
            if p.is_empty or p.area<22 or not boundary.covers(p.representative_point()):
                continue
            if p.intersection(union).area/p.area>.18 or p.distance(union)<2:
                continue
            props=f["properties"]
            class_=props.get("class") or "yes"
            if class_ in {"construction","demolished","ruins"}:
                continue
            t={"building":class_,"height":props.get("height"),"building:levels":props.get("num_floors")}
            names=props.get("names") or {}
            if isinstance(names,dict) and names.get("primary"): t["name"]=names["primary"]
            add_buildings(p,t,"o"+str(props.get("id",f.get("id",""))),"Overture Maps")
    for i,e in node_e.items():
        t=tags(e); x,y=nodes[i]
        p=Point(x,y)
        if not boundary.buffer(3).covers(p):
            continue
        if t.get("natural")=="tree":
            tree.append(dict(x=x,y=y,height=number(t.get("height")),tag="OSM 树节点"))
        if t.get("barrier") in {"gate","entrance","lift_gate"} or (label(t) and t.get("amenity") in {"library","theatre","canteen","university","arts_centre","auditorium"}):
            poi.append(dict(x=x,y=y,name=label(t),kind=t.get("barrier") or t.get("amenity"),key="n"+str(i)))
    campus=[b for b in bld if b["campus"]]
    report=dict(campus_building_objects=len(campus),context_building_objects=len(bld)-len(campus),
                campus_building_height_source=dict(Counter(b["height_source"] for b in campus)),
                campus_building_geo_source=dict(Counter(b["source"] for b in campus)),
                named_campus_buildings=sum(bool(b["name"]) for b in campus),
                road_areas=len(road),surface_areas=len(surface),mapped_trees=len(tree),poi=len(poi),
                area_m2=round(boundary.area,1))
    data=dict(schema_version=1,project="中国地质大学（北京）学院路主校区",units="meters",crs="EPSG:32650",
              utm_origin=[round(ox,6),round(oy,6)],campus_way=CAMPUS,source=SOURCE,campus=poly_json(boundary),
              context=poly_json(pad),buildings=bld,road_surfaces=road,area_surfaces=surface,trees=tree,
              fences=boundaries,points=poi,summary=report)
    assert report["campus_building_objects"]>=30, "Campus extract likely incomplete or incorrect"
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(data,ensure_ascii=False,separators=(",",":"))+"\n")
    print(json.dumps(report,ensure_ascii=False,indent=2))
if __name__=="__main__":
    main()
