"""Subset the SIL-OFL Noto Serif CJK SC face to the two plaque strings."""
import argparse
from pathlib import Path
from fontTools import subset
from fontTools.ttLib import TTFont

p=argparse.ArgumentParser(description=__doc__)
p.add_argument("font",type=Path)
p.add_argument("--index",type=int,default=2)
p.add_argument("--out",type=Path,default=Path(__file__).with_name("campus-plaque-glyphs.otf"))
a=p.parse_args()
f=TTFont(a.font,fontNumber=a.index)
o=subset.Options()
o.name_IDs=["*"]
o.notdef_glyph=True
s=subset.Subsetter(options=o)
s.populate(text="中国地质大学29")
s.subset(f)
for n in f["name"].names:
    if n.nameID in {1,3,4,6,16,17}:
        v={3:"CampusPlaqueGlyphs-Bold",6:"CampusPlaqueGlyphs-Bold",17:"Bold"}.get(n.nameID,"Campus Plaque Glyphs")
        n.string=v.encode(n.getEncoding(),errors="replace")
if "CFF " in f:
    c=f["CFF "].cff
    c.fontNames[:]=["CampusPlaqueGlyphs-Bold"]
    for t in c.topDictIndex:
        t.FamilyName="Campus Plaque Glyphs"
        t.FullName="Campus Plaque Glyphs Bold"
f.save(a.out)
