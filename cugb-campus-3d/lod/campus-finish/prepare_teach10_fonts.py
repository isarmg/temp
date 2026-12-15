"""Create two renamed SIL-OFL Noto CJK SC subsets."""
from pathlib import Path
from fontTools import subset
from fontTools.ttLib import TTFont
ROOT=Path('/usr/share/fonts/opentype/noto')
DATA=[('NotoSansCJK-Bold.ttc','B033PortalSans','教10楼'),('NotoSerifCJK-Bold.ttc','B033PortalSerif','马克思主义学院')]
for src,name,chars in DATA:
    font=TTFont(ROOT/src,fontNumber=2)
    options=subset.Options(); options.name_IDs=['*']; options.layout_features=[]
    tool=subset.Subsetter(options=options); tool.populate(text=chars);tool.subset(font)
    for rec in font['name'].names:
        if rec.nameID in {1,3,4,6,16,21}:rec.string=name.encode(rec.getEncoding())
        elif rec.nameID in {2,17,22}:rec.string='Regular'.encode(rec.getEncoding())
    if 'CFF ' in font:
        t=font['CFF '].cff
        for n in t.fontNames:t[n].FullName=name;t[n].FamilyName=name
        t.fontNames[:]=[name]
    assert all(ord(ch) in font.getBestCmap() for ch in chars)
    font.save(Path(__file__).parent/(name+'.otf'))
