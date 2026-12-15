"""Create all-building image sheets from actual individually rendered meshes."""
import json
from math import ceil
from PIL import Image,ImageDraw
from make_preview import OUT,font,ink,muted,paper,rule,text

source=OUT/"all-buildings"
rows=sorted(json.loads((source/"render-index.json").read_text()),key=lambda r:r["id"])
assert [r["id"] for r in rows]==[f"B{i:03d}" for i in range(1,115)]
pages=OUT/"sheets"
pages.mkdir(exist_ok=True)
per_page=20
n=ceil(len(rows)/per_page)
for number in range(n):
    objects=rows[number*per_page:(number+1)*per_page]
    W,H=1600,1380
    image=Image.new("RGB",(W,H),paper)
    d=ImageDraw.Draw(image)
    text(d,(54,30),"CAMPUS ATLAS   /   ALL BUILDINGS",font(15,True,True),muted)
    text(d,(54,54),"北地 · 逐栋渲染",font(36,True),ink)
    text(d,(1546,80),f"{objects[0]['id']}–{objects[-1]['id']}   /   {number+1:02d}·{n:02d}",font(21,True,True),muted,anchor="ra")
    d.line((54,111,1546,111),fill=rule,width=2)
    for i,row in enumerate(objects):
        x=54+(i%5)*302;y=129+(i//5)*296
        part=Image.open(source/row["file"]).convert("RGB").resize((284,198),Image.Resampling.LANCZOS)
        image.paste(part,(x,y))
        title=row["id"]+" · "+row["name"]
        while d.textlength(title,font=font(19,True))>284:title=title[:-2]+"…"
        text(d,(x,y+210),title,font(19,True),ink)
        src=row["source"]
        if "校方公开" in src:src="校方公开高度"
        elif "估算" in src:src="高度估算"
        elif "层数" in src:src="按层数换算"
        elif "OSM" in src:src="OSM 高度标注"
        text(d,(x,y+242),f"{row['height']:g} m · {src}",font(16),muted)
    d.line((54,1332,1546,1332),fill=rule,width=2)
    text(d,(54,1343),"同一 Blender 模型逐栋渲染；未标名／未标高对象保留原始不确定性。地图数据 © OpenStreetMap 贡献者。",font(15),muted)
    image.save(pages/f"cugb-buildings-{number+1:02d}.jpg",quality=90,subsampling=0,optimize=True)
print(f"{len(rows)} actual Blender close-ups, {n} sheets.")
