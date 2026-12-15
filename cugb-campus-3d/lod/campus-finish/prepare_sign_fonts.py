"""Create small reusable OFL subsets from stock Noto CJK TTC (SC index 2)."""
import argparse
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont

def make(source,dest,letters,newname):
    options=subset.Options()
    options.name_IDs=['*']
    options.name_legacy=True
    options.name_languages=['*']
    f=TTFont(source,fontNumber=2)
    s=subset.Subsetter(options=options)
    s.populate(text=letters)
    s.subset(f)
    for rec in f["name"].names:
        if rec.nameID in (1,3,4,6,16,18,21):
            tag=newname.replace(" ","") if rec.nameID==6 else newname
            rec.string=tag.encode(rec.getEncoding())
    if "CFF " in f:
        tab=f["CFF "].cff
        ps=newname.replace(" ","")
        tab.fontNames=[ps]
        for top in tab.topDictIndex:
            top.FullName=newname
            top.FamilyName=newname
    f.save(dest)

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--source",type=Path,default=Path("/usr/share/fonts/opentype/noto"))
    p.add_argument("--out",type=Path,default=Path(__file__).resolve().parent)
    a=p.parse_args()
    make(a.source/"NotoSansCJK-Bold.ttc",a.out/"EastCampusPlacardsSans.otf",
         "教3楼中国地质大学NO.3 TEACHING BUILDING","East Campus Placards Sans")
    make(a.source/"NotoSerifCJK-Regular.ttc",a.out/"EastCampusPlacardsSerif.otf",
         "信息工程学院数理School of Information Engineering","East Campus Placards Serif")
