"""Recreate the tiny simplified-Chinese sign font from Debian fonts-noto-cjk."""
from pathlib import Path
from fontTools import subset
from fontTools.ttLib import TTFont

f=TTFont("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",fontNumber=2)
opt=subset.Options()
opt.name_IDs=["*"]
opt.name_legacy=True
opt.name_languages=["*"]
sub=subset.Subsetter(options=opt)
sub.populate(text="中国地质大学北京 CHINA UNIVERSITY OF GEOSCIENCES BEIJING")
sub.subset(f)
name,ps="Yaolan Map Sign","YaolanMapSign"
for record in f["name"].names:
    if record.nameID in (1,3,4,6,16,18,21):
        record.string=(ps if record.nameID==6 else name).encode(record.getEncoding())
cf=f["CFF "].cff
cf.fontNames=[ps]
for t in cf.topDictIndex:
    t.FullName=name;t.FamilyName=name
f.save(Path(__file__).with_name("YaolanMapSign.otf"))
