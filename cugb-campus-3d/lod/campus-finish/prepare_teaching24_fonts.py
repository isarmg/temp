"""Produce the standalone OFL-relicensed-name font subsets for building plaques."""
from pathlib import Path
from fontTools import subset
from fontTools.ttLib import TTFont

here=Path(__file__).resolve().parent
for filename,name,source,chars in (
    ("Teaching24SignSans.otf","Teaching 24 Sign Sans","NotoSansCJK-Bold.ttc","教24楼"),
    ("Teaching24SignSerif.otf","Teaching 24 Sign Serif","NotoSerifCJK-Regular.ttc",
     "地球科学与资源学院经济管理学院School of Earth Sciences and Resources"),
):
    f=TTFont(Path("/usr/share/fonts/opentype/noto")/source,fontNumber=2)
    o=subset.Options();o.name_IDs=["*"];o.name_legacy=True;o.name_languages=["*"]
    s=subset.Subsetter(options=o);s.populate(text=chars);s.subset(f)
    ps=name.replace(" ","")
    for r in f["name"].names:
        if r.nameID in (1,3,4,6,16,18,21):
            r.string=(ps if r.nameID==6 else name).encode(r.getEncoding())
    cf=f["CFF "].cff;cf.fontNames=[ps]
    for t in cf.topDictIndex:t.FullName=name;t.FamilyName=name
    f.save(here/filename)
