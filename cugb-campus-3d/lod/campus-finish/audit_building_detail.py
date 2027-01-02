"""Audit the east scene's building identities and current visual evidence.

Reports the existing release, not work in progress; never infers detail from
polygon counts or assigns a real name to an unlabelled map footprint.
"""
import argparse
import gzip
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
DETAIL = {
    "B005": ("FACADES.md", "东、北外立面和入口；室内另有独立实景参考视点"),
    "B006": ("TEACHING-5.md", "东门中轴、前伸两翼、四柱门廊和手绘院名，北面次门与园路据全景核对；西、南侧及屋面简化，按较新照片不加旧顶字"),
    "B016": ("FACADES.md", "主入口、弓窗、两翼及彩绘台阶；北墙西段五窗轴已核，非整北墙"),
    "B017": ("YIFU.md / YIFU-EAST-WALL-2027.md / YIFU-EAST-CAP-2027.md", "南门、门楣、玻璃雨篷、长翼及西北局部实景；东中下窗及退进凹口；2026原照支持东南双现行盾徽及东上带窗区、北实墙，非测绘"),
    "B018": ("ADMIN-B018.md / ADMIN-INNER-FOLD-REVEALS.md", "行政楼东门、南翼、内院、西侧蓝玻璃转角；短北向内折立面四轴24浅凹窗及首层3窗双门实景，未知其余面不推断"),
    "B019": ("TEACHING.md / TEACH12-SIGN.md / B019-NORTH-WINDOW-REVEALS.md", "北入口、折角窗和外墙分带；西北楼牌经照片核实；北面低四层27真实浅凹窗，未知高层不推断"),
    "B023": ("CONFERENCE.md / B023-SW-SLOT-RECESS.md", "西门架、南柱廊、北门厅、东侧和西南石墩可编辑中英文题字；石墩双向高位20处浅凹窗；高度和背面非实测"),
    "B036": ("DINING-B036.md / B036-NW-CORNER-LOUVERS.md", "北门、四级踏步及六字格栅门头、东面弧窗与弧廊；西北转角65条连续百叶实景，余背面未测绘"),
    "B105": ("B105-NORTH-STAIR-RECESS.md / TEACH14-WEST-SERVICE-DOOR.md", "主入口、坡道及南端穿廊；北楼号牌、六层梯间及西南白门百叶实证，旧示意可逆保留，未推断内部梯段"),
}
PARTIAL = {
    "B066": ("B066-WEST.md / B066-SOUTH-RETURN.md", "西面分段窗带、首层玻璃门和木格栅；西南近角玻璃、窄框和檐口短返折；其余南面未核"),
    "B038": ("B038-SOUTH-REGISTERED-2027.md", "成府路南、清真餐厅以北家属区29号楼（高三楼）；南面按三站配准重建不等宽上窗、旧六网格可逆归档；北面及部分东西墙实证，名义估顶34.0m（非测绘）"),
    "B095": ("GRANDSTAND-B095.md / GRANDSTAND-NORTH-STAIR.md / GRANDSTAND-NORTH-WALL.md / WEST-TRACK.md", "已核波浪棚、分色座席、北端外梯与外梯内侧明见的斜顶实墙；西侧门窗位置、南端及准确尺寸未核"),
    "B025": ("TESTING-EAST-B025.md / TEACH11-SOUTHEAST.md / TESTING-SOUTH-UPPER-2027.md", "教11东侧入口、蓝牌及南端入口；南墙西中部70窗依据2016年1月历史街景，后续设备改造和遮挡处不推断"),
    "B033": ("TEACH10-WEST.md / TEACH10-SOUTHWEST-EVIDENCE.md / TEACH10-WEST-PLANTER.md / TEACH10-EAST-UPPER-2027.md / TEACH10-SOUTH-TIP-2027.md", "南翼楼西门、花池、南墙西端及东翼南短墙据实景；东短墙两排14窗与南端两窄窗有2023多站证据；不推地铁遮挡首层"),
    "B020": ("LECTURE-HALL-B020.md / LECTURE-HALL-NORTH.md", "西面方砖和角门、南面玻璃窗带；北面据两向实景补六组可见窗及灰绿方砖；东面与遮挡处未核"),
    "B059": ("B059-NORTH-2026.md", "2026校方改造后照片的北长墙三排白窗、两处灰石门套，及原南墙窗排和东翼折角"),
    "B064": ("B064-SOUTHEAST-2026.md / B064-EAST-LOWER-REVEALS.md", "北墙与新通道保留；东南近端四轴、楼牌与南墙灰石门套；东短墙首层第二第三白框窗据2026照片，不恢复拆前外观"),
    "B024": ("DORM-WEST-9-15-16.md", "主路所见南长墙四排旧窗、红砖与灰梁柱；未把首层窗当作入口"),
    "B026": ("DORM-WEST-9-15-16.md", "按全景核楼名和西面可辨窗格；不补树后入口和背面"),
    "B028": ("DORM-WEST-9-15-16.md", "校方六层；西墙玫红砖和连排窗、北翼短回面与可见台阶门廊；其余面和高度非实测"),
    "B012": ("DORM-17-19.md", "南凹庭、成组白框窗及两端开敞阳台据校方照片；未定楼层口径，其余面低细节"),
    "B021": ("DORM-17-19.md", "西南折角、砖阳台和学17楼牌；东长墙 i4 及东北折角 i0–3 已合入，其余缺口见逐面表"),
    "B022": ("CANTEENS.md / B022-SOUTHWEST-RETURN.md / B022-EAST-NORTH-EAVE095.md", "南面出口、东长墙入口、西南短墙三窗及折边百叶；东侧北翼8.07m灰檐及设备外轮廓实景"),
    "B027": ("CANTEENS.md", "校方清真餐厅；095东面灰百叶、偏门、小篷和相邻低砖附翼；背面与附翼深度未核"),
    "B014": ("DORM-EAST.md / DORM14-NORTH-EVIDENCE.md", "夏日广场东侧凹庭五层暖砖与翼端封窗、南墙东端约6米首层窗及栏杆、北面广场侧可辨低窗、红裙和护栏；其余外墙与主入口未核"),
    "B015": ("DORM-EAST.md / B015-NE-NORTH-FOUR-LEVELS114.md", "北面红砖灰框窗、深蓝灰基脚、可见北门；西短面三处浅色挑阳台；东北翼实景四层，中段旧五排仍为估配"),
    "B007": ("TEACHING-1.md / TEACHING-CORNERS.md / TEACH1-WEST.md", "南墙和东、西短面；西短面 i2 的主要窗列、浅窗裙与棚沿经双视角核对；北墙及被遮挡入口未核"),
    "B008": ("TEACHING-EAST.md / EAST-SIGNAGE.md / TEACHING-CORNERS.md / TEACH3-WEST.md / TEACH3-MATH-CANOPY.md / TEACH3-WEST-WING-NORTH-RETURN.md / TEACH3-EAST-UPPER-2027.md", "南立面及字牌、西门雨罩、西墙及短墙；2023实景纠正东面上两排10窗，遮挡下部不猜测"),
    "B009": ("TEACHING-24.md / TEACHING-24-ENDS.md / TEACH2-CORNER.md / TEACH2-NORTH.md / TEACH2-SOUTH-EAST-LAWN.md / TEACH2-NW-UPPER-2027.md", "南院宽檐、学院牌与东草带、东侧窗；北面西短翼低窗及中上5窗实景，未知遮挡部分不推断；不补东侧入口"),
    "B010": ("RESEARCH.md / RESEARCH-GARDEN.md / RESEARCH-EAST-UPPER.md", "南面、近东三组低窗及东返局部上墙、两侧种植；屋面三段航影近似退台（非实测）；北墙、东墙其余未核"),
    "B011": ("TEACHING-EAST.md / TEACHING-13-WEST.md", "既有北、东入口；新增西门雨篷、石阶、沿墙坡道和三道悬挑走廊；12根栏杆立柱接地校验通过；更高处和南面仍低细节"),
    "B029": ("TEACHING-24.md / TEACHING-24-ENDS.md / TEACH4-NORTH.md / TEACH4-NORTH-DRAIN.md / TEACH4-WEST.md / TEACH4-WING-ENTRY.md / TEACH4-SOUTH-NARROW.md / TEACH4-SOUTH-TIP-2027.md", "南临路小门、东南近角、北凹坡道及落水管、西短面和西翼侧门实证；东翼朝南短面两排六窗，原雨管勒脚与步道保留"),
    "B065": ("HISTORY-MUSEUM.md / HISTORY-MUSEUM-EAST.md / HISTORY-MUSEUM-NORTH.md / B065-SOUTH-RIBBON.md / B065-NORTH-CLADDING.md", "西面门牌与坡道；东面五组窗及玻璃雨篷，北短面横窗、竖暗槽及分层带；南墙13.90m双排横窗及石裙实证"),
}
ACTIVE = {}
LABEL = {"A": "重点外部已精修", "B": "仅部分立面或来源示意", "C": "粗体量或通用外观"}


def difference(layer_path, names_path):
    with gzip.open(layer_path, "rt") as stream:
        source = json.load(stream)
    names = {r["id"]: r for r in json.loads(names_path.read_text(encoding="utf8"))["corrections"]}
    omit=json.loads((HERE/"owner-scope-exclusions.json").read_text(encoding="utf8"))["building_ids"]
    rows = []
    for row in sorted(source["buildings"], key=lambda row: row["archive_code"]):
        code = row["archive_code"]
        if not row["campus"] and code != "B023":
            continue
        if code in omit:
            assert omit[code]==row["key"]
            continue
        corrected = names.get(code)
        if corrected and corrected["osm"] != row["key"]:
            raise ValueError(f"Identity changed: {code}")
        name = corrected["name"] if corrected else (row.get("name") or "未确认楼名")
        if code in {"B101", "B104"}:
            info={"B101":("学院路西侧开放浅色条带（原误标建筑）","B101-OPEN-STRIP.md","保留档案，隐藏错误的11.2米概念楼、示意窗及编号；浅灰硬质条带以多版本原生影像核证，不认定用途"),
                  "B104":("南翼楼北侧开放绿地（原误标建筑）","SOUTHWING-NORTH-GARDEN.md","保留原档案，隐藏错误的15.2米楼体与示意门窗；按校方原照和多期正射建开放绿地、弯径、代表性树木；北立面与精确单株位置未确认")}
            title,ref,note=info[code]
            rows.append((code,title,row["key"],"非建筑",ref,note,""))
            continue
        if code=="B102":
            rows.append((code,name,row["key"],"C","B102-ROOF-EVIDENCE.md","多版本浅灰屋面和足迹已核；高度、立面和模板窗未核，原几何保留",""))
            continue
        if code=="B030":
            rows.append((code,"校医院公共卫生部",row["key"],"B","B030-IDENTITY-2027.md / B030-WEST-MID-2027.md / HEALTH-CENTER.md",
                         "2016–17校方双锚与2025–26现用信息确认北侧平房公卫部；原OSM同名、B030档案与B031门诊身份分离；低红瓦屋及西墙中段已验",""))
            continue
        if code=="B032":
            rows.append((code,"海业楼（海业商务发展中心）",row["key"],"B","B032-RECHECK.md / B032-EAST-UPPER-2027.md / B032-SOUTH-UPPER-2027.md",
                         "校方图和公开登记核实身份；东短墙三窗及南墙东段五组高窗有2020及2023多站证据；历史门店及遮挡首层西段未恢复",""))
            continue
        if code in DETAIL:
            tier, (ref, note) = "A", DETAIL[code]
        elif code in PARTIAL:
            tier, (ref, note) = "B", PARTIAL[code]
        elif row.get("landmarks", {}).get("profile"):
            tier, ref, note = "B", row["landmarks"]["source"], "有公开参考和程序示意，未逐面校核"
        else:
            tier, ref, note = "C", "", "地图外轮廓、估高或通用窗格；不是实景外立面"
        rows.append((code, name, row["key"], tier, ref, note, ACTIVE.get(code, "")))
    if len(rows) != 44 or len({r[0] for r in rows}) != 44:
        raise ValueError("Expected 44 default in-scope roots before two retained exceptions")
    with gzip.open(HERE.parents[1]/"model/campus-layers.json.gz","rt") as stream:
        full=json.load(stream)
    b,=[b for b in full["buildings"] if b["key"]=="w244249223" and b["name"]=="学18楼"]
    assert "B013" not in {row[0] for row in rows}
    rows.append(("B013",b["name"],b["key"],"B","DORM-17-19.md","南东两向局部据公开全景；西界外单栋例外，其他西区不做",""))
    health,=[b for b in full["buildings"] if b["key"]=="w436059505" and b["name"]=="中国地质大学校医院"]
    assert "B031" not in {row[0] for row in rows}
    rows.append(("B031","中国地质大学社区卫生服务中心",health["key"],"B","HEALTH-CENTER.md",
                 "公开全景的青玻璃东端、南侧折返及红砖长翼；西界外单栋例外",""))
    return sorted(rows)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--layers", type=Path, default=HERE.parent / "conference-east/scope-layers.json.gz")
    p.add_argument("--names", type=Path, default=HERE / "verified-building-names.json")
    a = p.parse_args()
    records = difference(a.layers, a.names)
    print("档案编号\t楼名\t底图编号\t质量档\t参考\t已核范围\t下一步（尚未合入）")
    for record in records:
        print("\t".join(record))
