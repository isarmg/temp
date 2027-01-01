"""Rename and subset OFL Noto Serif CJK SC Bold glyphs used in the two-character sign."""
import argparse
from pathlib import Path
from fontTools import subset
from fontTools.ttLib import TTFont
p=argparse.ArgumentParser();p.add_argument('--source',type=Path,default=Path('/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc'));p.add_argument('--output',type=Path,default=Path(__file__).with_name('SenyuanDiliTitle.otf'));a=p.parse_args()
f=TTFont(a.source,fontNumber=2);o=subset.Options();o.name_IDs=['*'];o.name_legacy=True;o.name_languages=['*'];s=subset.Subsetter(options=o);s.populate(text='砥砺');s.subset(f)
name='Senyuan Dili Title';ps=name.replace(' ','')
for r in f['name'].names:
    if r.nameID in (1,3,4,6,16,18,21):r.string=(ps if r.nameID==6 else name).encode(r.getEncoding())
tab=f['CFF '].cff;tab.fontNames=[ps]
for top in tab.topDictIndex:top.FullName=name;top.FamilyName=name
f.save(a.output)
