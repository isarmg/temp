"""Draw mapped building outlines over native Sentinel-2, without adding pixels."""
import gzip
import json
import os
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont

HERE=Path(__file__).resolve().parent
D=json.load(gzip.open(HERE.parent/"conference-east/scope-layers.json.gz","rt"))
M=json.loads((HERE/"scene.json").read_text())
img=Image.open(HERE/"cugb-east-sentinel2-overlay.png").convert("RGBA")
factor=12
bg=Image.new("RGB",(1008,832),"#e9eeea")
raw=img.resize((img.width*factor,img.height*factor),Image.Resampling.NEAREST)
anchor=(54,83)
bg.paste(raw,anchor,raw)
draw=ImageDraw.Draw(bg)
font_path=os.environ.get("CUGB_CJK_FONT","/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc")
f=lambda a:ImageFont.truetype(font_path,a,index=2 if font_path.endswith(".ttc") else 0)
draw.text((54,21),"学院路 · 国际会议中心及以东",font=f(32),fill="#193c30")
draw.text((54,58),M["id"]+"  ·  原生真彩色 10 m",font=f(16),fill="#315747")
left,top=M["geotransform"][0],M["geotransform"][3]
ox,oy=M["local_utm_origin"]
def uv(x,y):
    return (anchor[0]+factor*(x+ox-left)/10,anchor[1]+factor*(top-y-oy)/10)
for o in D["buildings"]:
    if not o["campus"]:continue
    coords=[uv(x,y) for x,y in o["polygon"][0]]
    draw.line(coords+[coords[0]],fill="#e9e6b0" if o["key"]!="w299166909" else "#ffd052",width=1 if o["key"]!="w299166909" else 3)
draw.line((54,790,174,790),fill="#193c30",width=4)
draw.text((184,779),"100 m",font=f(16),fill="#193c30")
draw.text((345,778),"2026‑09‑23  ·  最近邻显示，无超分  ·  边界和轮廓来自 OSM",font=f(15),fill="#315747")
bg.save(HERE/"sentinel2-east-alignment.jpg",quality=94,subsampling=0,optimize=True)
