"""Reproduce the tiny legally redistributable exterior-sign subset."""
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools import subset
P=Path(__file__).resolve().parent
f=TTFont('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',fontNumber=2)
o=subset.Options();o.name_IDs=['*'];o.name_legacy=True;o.name_languages=['*'];q=subset.Subsetter(options=o);q.populate(text='ABC中国农业银行24h自助');q.subset(f)
n=f['name'];names={1:'Library South Service Sans',2:'Regular',3:'LibrarySouthServiceSans-Regular 1.0',4:'Library South Service Sans Regular',6:'LibrarySouthServiceSans-Regular',16:'Library South Service Sans',17:'Regular'}
for rec in n.names:
 if rec.nameID in names:rec.string=names[rec.nameID].encode(rec.getEncoding(),errors='replace')
if 'CFF ' in f:
 c=f['CFF '].cff;c.fontNames=['LibrarySouthServiceSans-Regular'];t=c.topDictIndex[0];t.FamilyName='Library South Service Sans';t.FullName='Library South Service Sans Regular'
f.save(P/'LibrarySouthServiceSans.otf')
