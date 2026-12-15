from pathlib import Path
from fontTools import subset
from fontTools.ttLib import TTFont

HERE = Path(__file__).resolve().parent
DISTROS = Path("/usr/share/fonts/opentype/noto")
for family, source, glyphs in (
    ("B025 Sign Serif","NotoSerifCJK-Regular.ttc","材料科学与工程学院"),
    ("B025 Sign Sans","NotoSansCJK-Bold.ttc","能源学院入口"),
):
    # Debian Noto TTC, SC index from name table rather than positional assumption.
    for i in range(10):
        try:
            font = TTFont(DISTROS/source, fontNumber=i)
        except Exception as exc:
            raise RuntimeError(f"No SC face in {source}") from exc
        if " CJK SC" in (font["name"].getDebugName(1) or ""):
            break
        font.close()
    else:
        raise RuntimeError(source)
    opt=subset.Options()
    opt.name_IDs=["*"]
    opt.name_languages=["*"]
    cut=subset.Subsetter(options=opt); cut.populate(text=glyphs); cut.subset(font)
    for record in font["name"].names:
        if record.nameID in (1,2,3,4,6,16,17):
            label = "Regular" if record.nameID in (2,17) else family
            if record.nameID == 6:
                label=family.replace(" ","")+"-Regular"
            record.string=label.encode(record.getEncoding())
    if "CFF " in font:
        name=family.replace(" ","")+"-Regular"
        font["CFF "].cff.fontNames[:] = [name]
        top=font["CFF "].cff.topDictIndex[0]
        top.FullName=family+" Regular"
        top.FamilyName=family
    dest=HERE/(family.replace(" ","")+".otf")
    font.save(dest)
    font.close()
