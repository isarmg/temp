"""Compose the actual Blender close-ups into one public preview sheet."""
import json
from PIL import Image,ImageDraw
from make_preview import ROOT,OUT,font,ink,muted,paper,rule,text
from pathlib import Path
source=OUT/"individual"
index=json.loads((source/"render-index.json").read_text())
page=Image.new("RGB",(1600,1100),paper)
d=ImageDraw.Draw(page)
text(d,(60,43),"CAMPUS ATLAS   /   BUILDINGS",font(17,True,True),muted)
text(d,(60,69),"北地 · 地标建筑近景",font(40,True),ink)
text(d,(1540,102),"同一份 Blender 原生模型逐栋渲染",font(21),muted,anchor="ra")
d.line((60,134,1540,134),fill=rule,width=2)
for i,row in enumerate(index[:6]):
    x=60+(i%3)*500;y=157+(i//3)*450
    im=Image.open(source/row["file"]).convert("RGB").resize((480,335),Image.Resampling.LANCZOS)
    page.paste(im,(x,y))
    text(d,(x,y+343),row["id"]+" · "+row["name"],font(25,True),ink)
    text(d,(x,y+379),f"{row['height']:g} m · "+row["source"],font(17),muted)
d.line((60,1050,1540,1050),fill=rule,width=2)
text(d,(60,1067),"© OpenStreetMap 贡献者　·　参考照片只用于建立几何辨识线索，未复制立面照片或纹理。",font(15),muted)
page.save(OUT/"cugb-landmarks.jpg",quality=93,subsampling=0,optimize=True)
