from pathlib import Path
from fontTools import subset
from fontTools.ttLib import TTFont

p=Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc")
for i in range(10):
    font=TTFont(p,fontNumber=i)
    if "CJK SC" in (font["name"].getDebugName(1) or ""):
        break
    font.close()
else:
    raise RuntimeError("No Noto Sans CJK SC Bold face")
opts=subset.Options()
opts.name_IDs=["*"]
opts.name_languages=["*"]
cut=subset.Subsetter(options=opts)
cut.populate(text="出入口")
cut.subset(font)
family="B012 Porch Plates"
for rec in font["name"].names:
    if rec.nameID in (1,2,3,4,6,16,17):
        label="Bold" if rec.nameID in (2,17) else family
        if rec.nameID==6:label="B012PorchPlates-Bold"
        rec.string=label.encode(rec.getEncoding())
if "CFF " in font:
    cff=font["CFF "].cff
    cff.fontNames[:]=["B012PorchPlates-Bold"]
    cff.topDictIndex[0].FamilyName=family
    cff.topDictIndex[0].FullName=family+" Bold"
font.save(Path(__file__).resolve().with_name("B012PorchPlates.otf"))
