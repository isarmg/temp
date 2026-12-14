"""Generate the presentation plate and analytical campus map from project artifacts."""
import gzip
import json
import os
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont

ROOT=Path(__file__).resolve().parent
MODEL=ROOT/"model"
OUT=ROOT/"preview"
OUT.mkdir(exist_ok=True)

def font(sz,bold=False,latin=False):
    if latin:
        p="/usr/share/fonts/truetype/dejavu/DejaVuSans"+("-Bold" if bold else "")+".ttf"
        return ImageFont.truetype(os.environ.get("CUGB_LATIN_FONT") or p,sz) if Path(os.environ.get("CUGB_LATIN_FONT") or p).exists() else ImageFont.load_default(size=sz)
    override=os.environ.get("CUGB_CJK_FONT")
    p=override or "/usr/share/fonts/opentype/noto/NotoSansCJK-"+("Bold" if bold else "Regular")+".ttc"
    return ImageFont.truetype(p,sz,index=2 if p.endswith(".ttc") else 0)

def text(d,xy,string,font_,fill,**opts):d.text(xy,string,font=font_,fill=fill,**opts)

with gzip.open(MODEL/"campus-layers.json.gz","rt",encoding="utf-8") as fp:
    data=json.load(fp)

paper="#f3f1e9";ink="#253936";muted="#536d62";accent="#537664"
rule="#b9c2b5"; sand="#bda790"

def header(d,title,subtitle):
    d.line((64,133,1536,133),fill=rule,width=2)
    text(d,(64,42),"CAMPUS ATLAS   /   CUGB–01",font(17,True,True),muted)
    text(d,(64,70),title,font(38,True),ink)
    text(d,(1536,99),subtitle,font(20),muted,anchor="ra")

def landscape_card():
    im=Image.open(MODEL/"cugb-campus-raw.png").convert("RGB")
    im=im.crop((40,144,1400,891))
    im=im.resize((1472,808),Image.Resampling.LANCZOS)
    out=Image.new("RGB",(1600,1090),paper)
    out.paste(im,(64,154)); d=ImageDraw.Draw(out)
    header(d,"中国地质大学（北京）","学院路主校区   /   斜俯视图")
    d.rectangle((64,982,1536,1039),fill="#e9ebe1")
    text(d,(84,996),"114  栋校内建筑对象        43  栋有地图名称       1:1  米制模型",font(22,True),ink)
    text(d,(1517,1000),"Blender 4.3  ·  可编辑体块",font(17,True),accent,anchor="ra")
    text(d,(64,1055),"© OpenStreetMap 贡献者   ·   建筑高度分级标注；绿化、门窗与部分建筑高度为示意或估算。",font(15),muted)
    out.save(OUT/"cugb-campus-overview.jpg",quality=93,subsampling=0,optimize=True)

def geom(img,rings,xy,col,outline=None):
    ring=rings[0]; pts=[xy(x,y) for x,y in ring]
    D=ImageDraw.Draw(img)
    if len(rings)==1:
        D.polygon(pts,fill=col)
    else:
        mask=Image.new("L",img.size,0);g=ImageDraw.Draw(mask)
        g.polygon(pts,fill=255)
        for h in rings[1:]:g.polygon([xy(x,y) for x,y in h],fill=0)
        img.paste(col,(0,0,*img.size),mask)
    if outline:
        D.line(pts+[pts[0]],fill=outline,width=1,joint="curve")

def topo():
    out=Image.new("RGB",(1600,1120),paper)
    anchor=data["context"][0];xx,yy=zip(*anchor)
    scale=min(1300/(max(xx)-min(xx)),810/(max(yy)-min(yy)))
    def xy(X,Y):
        return (round(800+(X-(min(xx)+max(xx))/2)*scale),round(569-(Y-(min(yy)+max(yy))/2)*scale))
    geom(out,data["context"],xy,"#d7ddd4")
    geom(out,data["campus"],xy,"#e9e3d4","#98a392")
    for r in data["area_surfaces"]:
        colors={"pitch":"#98b6a2","track":"#b9847c","park":"#bccbad","garden":"#bccbad","construction":"#d6be87"}
        geom(out,r["polygon"],xy,colors.get(r["kind"],"#dbd2ba"))
    for r in sorted(data["road_surfaces"],key=lambda p:p["width"]):
        geom(out,r["polygon"],xy,"#b0b9b4" if r["width"]>=5 else "#d1d2c4")
    for r in data["buildings"]:
        h=r["height_source"]
        col=("#476260" if h in {"OSM 标注高度","校方公开建筑高度"} else "#799b8c" if "层数" in h else "#c0a58e") if r["campus"] else "#aab3b0"
        geom(out,r["polygon"],xy,col,"#838d83")
    d=ImageDraw.Draw(out)
    campus=[xy(x,y) for x,y in data["campus"][0]]
    d.line(campus+[campus[0]],fill="#496859",width=3,joint="curve")
    header(d,"学院路主校区 · 总平面","地理信息层   /   北向朝上")
    d.polygon([(1466,185),(1457,209),(1466,204),(1475,209)],fill=ink)
    text(d,(1466,173),"N",font(16,True,True),ink,anchor="mm")
    d.line([(65,980),(65+100*scale,980)],fill=ink,width=3)
    d.line([(65,974),(65,985)],fill=ink,width=2)
    d.line([(65+100*scale,974),(65+100*scale,985)],fill=ink,width=2)
    text(d,(65,991),"100 m",font(16,False,True),muted)
    lab=[
       ("科研楼","科研楼"),("综合楼","综合教学楼"),("中国地质图书馆","图书馆"),("地大国际会议中心","国际会议中心"),
       ("地大体育馆","体育馆"),("教1楼","教1楼"),("教2楼","教2楼"),("逸夫楼","逸夫楼"),
       ("综合办公楼","行政楼"),("学19楼","学19楼"),("中国地质大学东门","东门"),
       ("西操场","西操场"),("东操场","东操场"),("夏日广场","夏日广场")
    ]; reserved=[]
    def collide(a,b):
        return a[0]<b[2]+5 and a[2]+5>b[0] and a[1]<b[3]+5 and a[3]+5>b[1]
    for target,label in lab:
        location=next((b["location"] for b in data["buildings"] if b["name"]==target and b["campus"]),None)
        if location is None:
            location=next(([p["x"],p["y"]] for p in data["points"] if p["name"]==target),None)
        if location is None:
            for s in data["area_surfaces"]:
                if s["name"]==target:
                    rr=s["polygon"][0];location=[sum(p[i] for p in rr)/len(rr) for i in range(2)];break
        if location is None: continue
        x,y=xy(*location)
        w=round(d.textlength(label,font=font(17,True)))+15
        choices=[(x+17,y-17),(x-w-17,y-17),(x+17,y+11),(x-w-17,y+11),
                 (x+29,y-41),(x-w-29,y+23),(x+40,y-48),(x-w-40,y-49)]
        for x0,y0 in choices:
            rect=(x0,y0,x0+w,y0+29)
            if 55<x0 and x0+w<1543 and 162<y0<938 and not any(collide(rect,r) for r in reserved):
                target_x=x0 if x0>x else x0+w
                d.line((x,y,target_x,y0+14),fill="#56786a",width=1)
                d.ellipse((x-3,y-3,x+3,y+3),fill="#3b665a")
                d.rounded_rectangle(rect,radius=3,fill=paper,outline="#8fa295")
                text(d,(x0+7,y0+3),label,font(17,True),ink)
                reserved.append(rect);break
    d.line((65,1027,1535,1027),fill=rule,width=2)
    for k,(col,lab) in enumerate([("#476260","公开标注高度"),("#799b8c","按地图层数换算"),("#c0a58e","高度估算"),("#d6be87","地图标示施工区")]):
        x=65+k*240; d.rounded_rectangle((x,1048,x+22,1070),radius=3,fill=col)
        text(d,(x+34,1045),lab,font(17),ink)
    text(d,(1534,1051),"位置参考 · 不是校方工程测绘图",font(16),muted,anchor="ra")
    out.save(OUT/"cugb-campus-plan.png",optimize=True)

landscape_card()
topo()
