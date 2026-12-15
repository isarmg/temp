"""Reproducibly subset the readable parts of the official photograph's plaque."""
from pathlib import Path
from fontTools import subset
from fontTools.ttLib import TTFont

p=Path(__file__).resolve().parent
f=TTFont("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",fontNumber=2)
o=subset.Options();o.name_IDs=["*"];o.name_legacy=True;o.name_languages=["*"]
s=subset.Subsetter(options=o);s.populate(text="教12楼");s.subset(f)
name,ps="Teach 12 Placard Sans","Teach12PlacardSans"
for r in f["name"].names:
    if r.nameID in (1,3,4,6,16,18,21):
        r.string=(ps if r.nameID==6 else name).encode(r.getEncoding())
cf=f["CFF "].cff;cf.fontNames=[ps]
for t in cf.topDictIndex:
    t.FullName=name;t.FamilyName=name
f.save(p/"Teach12PlacardSans.otf")
