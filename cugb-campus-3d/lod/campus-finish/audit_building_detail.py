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
    "B005": ('FACADES.md / B005-GYM-NORTHEAST-STAIR.md / B005-SOUTHEAST-MAKER-STAIR.md / B005-SOUTH-APPROACH-MAKER.md / B005-WEST-ROOF-COVER.md / GYM-CREST-2026.md / GYM-NORTH-LINK.md', '东、北入口与体育馆室内独立视点；东北二层外梯及东南创客彩阶沿南墙纠正，东南灰石坪、北侧接道；西屋面长形覆面及新版盾徽局部核证，余屋面高差与背面非测绘。'),
    "B006": ('TEACHING-5.md / TEACH5-WEST-SOUTH.md / TEACH5-WEST-CENTRE.md / TEACH5-WEST-NORTH-RETURN-2027.md / TEACH5-WEST-SOUTH-LOWER-2027.md / TEACH5-EAST-SOFFIT-2027.md / TEACH5-ROOF-2026.md / TEACH5-ROOF-MAST-2026.md', '东门中轴、前伸两翼、四柱门廊、院名与北面次门；西南翼上8窗及下排1窗、西北内返3窗、可见西中央局部；东门廊实见板底、屋面和杆件形态；未证西南低墙、其他开口与屋面细节不补旧顶字。'),
    "B016": ('FACADES.md / LIBRARY-NORTH.md / LIBRARY-EAST-ENTRY.md / LIBRARY-EAST.md / LIBRARY-WEST.md / LIBRARY-TERRACE.md / B016-ROOF-FIELDS-2027.md / B016-SOUTH-SERVICE.md / B016-EAST-PAVING.md / B016-WEST-PAVING.md / B016-NW-GRASS-CORE-2027.md / B016-SW-FLOWERBED-2027.md', '主入口、弓窗、两翼和彩绘台阶，东凹入口/雨棚、西面及北墙西段五窗轴；南阶服务标识、东花床/浅石坪、西侧接地及西北实景草坪40.717㎡/4.70m短石缘、西南花带内核6.698㎡/8.41m石缘，五大屋面分区。北墙余部、屋面阵列用途及高差未测绘。'),
    "B017": ('YIFU.md / YIFU-EAST-WALL-2027.md / YIFU-EAST-CAP-2027.md / YIFU-CURRENT-CREST.md / YIFU-WEST-CAP-2027.md / B017-ROOF-FIELDS.md / YIFU-NORTH-RAMP.md / YIFU-NORTH-WALK-2027.md', '两处南门及五字门楣、玻璃雨篷，西北局部及西灰檐三排12窗；东中下54窄窗和7浅凹口、东上带窗区与北实墙、两处现行盾徽；屋面2实见凸体，遮挡墙和实际高差非测绘。'),
    "B018": ('ADMIN-B018.md / ADMIN-INNER-FOLD-REVEALS.md / ADMIN-WEST-COURT-LINK.md / ADMIN-EAST-APRON-2027.md / B018-ROOF-CORE-2027.md / B018-B105-UPPER-LINK-2027.md', '行政楼东门、南翼、内院、西侧玻璃转角；内折四轴24浅凹窗及首层可辨3窗双门、东/西院实际接面、东翼屋面矩形凸体及与教14楼间实景上部连接壳，原地面通道保留。北端其余遮挡和精确屋面高度未测绘。'),
    "B019": ('TEACHING.md / TEACH12-SIGN.md / B019-NORTH-WINDOW-REVEALS.md / B019-EAST-LOWER-REVEALS.md / B019-WEST-ALLEY074.md / B019-ROOF-FIELDS.md / TEACH12-FRONTAGE.md / B019-NE-HEDGE-2027.md', '北入口、折角窗和外墙分带、西北蓝白楼牌；北低四层27浅凹窗、近北东面5真实浅凹窗及西通道，屋面两处稳定凸体、东墙近北7.6m低绿篱（9.12㎡）；其他牌、高层及遮挡首层不推断。'),
    "B023": ('CONFERENCE.md / B023-SW-SLOT-RECESS.md / CONFERENCE-NORTH.md / CONFERENCE-WEST-HIGH-SIGN.md / B023-SE-EAST-SLOT-RECESS.md / B023-ATRIUM-GRID.md / B023-SOUTH-ROOF-COVER.md / B023-ROOF-FIELDS.md / B023-NORTH-EAST-GRASS-2027.md / B023-NORTH-EAST-APPROACH-2027.md', '会议中心西门架、南柱廊、北门厅、东/西南题字、西南双向及东南东面各20处高位真凹窄窗；中庭48格采光架、南楼屋面色区及北塔2凸体、北塔东侧53.4265㎡草坪木栅、北门近端13.3155㎡硬质通行面（原阶和道路保留），背面遮挡与名义高度非实测。'),
    "B036": ('DINING-B036.md / B036-NW-CORNER-LOUVERS.md / DINING-NORTH-ACCESS.md / DINING-NORTH-WEST-RIBS.md / DINING-SOUTH-HIGHFACE.md / B036-EAST-GLASS-CORE-2026.md / B036-SOUTHEAST-ARC-REGISTRATION.md / B036-ROOF-COVER.md / B036-NORTH-PORTAL-2027.md', '北门双站重配准窄门、四阶及东侧真实长向坡（名义长4.05m）、双横杆、东段四对低窗与三石肋；北门西肋，东中央2025–26蓝玻璃幕墙、东南弧廊及低红窗盒/低蓝翼校正，西北65条连续百叶、南高牌、东北双片屋面；其他背墙及门阶非测绘。'),
    "B105": ('TEACHING.md / B105-NORTH-STAIR-RECESS.md / TEACH14-WEST-SERVICE-DOOR.md / B105-NORTH-DISPLAY-SHELTERS.md / B105-ROOF-WEST-PROJECTIONS.md / B105-ROOF-NORTH-FIELDS-2027.md / TEACH14-EAST-APRON-2027.md / B105-EAST-SOUTH-LAWN.md / B018-B105-UPPER-LINK-2027.md / B105-EAST-SOUTH-STONE-2027.md', '地调楼东入口、玻璃雨篷坡道、南穿廊，北楼号和六层真凹梯窗、西南白门百叶与北两处橱窗；东院石坪/南窄绿带及南段26.7m、133.5344㎡原路灰石材质续段（原几何保持）、西屋面4凸体及北部色区、与办公楼的上部连接外壳，地面保留净空；未知背墙与内部梯段不补。'),
}
PARTIAL = {
    "B066": ('B066-WEST.md / B066-SOUTH-RETURN.md / B066-NORTH-DOOR.md / B066-SOUTH-FACADE.md / B066-ROOF-FORMS.md / B066-EAST-LANE-BRICK059.md / B065-B066-LANE-SHOULDERS.md', '锅炉房西面分段窗、玻璃门和木格栅、西南折返及南面可辨段，北西端单门；屋面可辨形体、东夹巷砖面与南北院接地。东立面及南北其余无遮挡细节仍待核。'),
    "B038": ('B038-SOUTH.md / B038-SOUTH-REGISTERED-2027.md / B038-NORTH-GLOBAL-REBUILD.md / B038-EAST-END.md / B038-WEST-CORNER.md / B038-HEIGHT-THREE-PANOS.md / B038-ROOF-2026.md', '成府路南家属区29号楼（高三楼），南面三站配准不等宽上窗、原旧六网格归档，北11排灰带/两组红凹区及东北红端和西端局部；名义估顶34.0m、屋面件保留，不称全立面及实际楼高测绘。'),
    "B095": ('GRANDSTAND-B095.md / GRANDSTAND-NORTH-STAIR.md / GRANDSTAND-NORTH-WALL.md / WEST-TRACK.md / GRANDSTAND-WEST-SHELL.md / GRANDSTAND-WEST-NORTH-OPENINGS.md / B095-CENTER-ENTRY.md / B095-NORTH-FRONT-CAGES.md / GRANDSTAND-SOUTH-FRONT-CAGES-2027.md / GRANDSTAND-CENTRAL-GLASS-2026.md / B095-WEST-APPROACH-2027.md', '西看台25跨波浪棚、分色座席、北外梯及斜墙、西墙局部；东前北8窗及笼、中央双门4窗、南翼15护栏窗（10深笼5保守浅栏），中央高玻璃围合与西接坪；南端后部及准确尺寸仍未核。'),
    "B025": ('TESTING-EAST-B025.md / TEACH11-SOUTHEAST.md / TESTING-SOUTH-UPPER-2027.md / TESTING-WEST-RETURN-RUNS-2027.md / TESTING-WEST-TOP-EXTENSION-2027.md / TESTING-NORTHWEST-2027.md / TESTING-NORTH-END-2027.md / TESTING-ROOF-VISIBLE.md / B025-ROOF-FIELDS-2027.md / TEACH11-SOUTH-ENTRY-WALK-2027.md', '教11东入口、蓝牌与南端入口；2016历史南上70窗、西北25窗及北端6开口、西翼顶窗和外露轮廓、屋顶可见凸体及两期航片三处保守色区180.797㎡；南门接道已核。其余北西遮挡、未知低层及后来设备不推断。'),
    "B033": ('TEACH10-WEST.md / TEACH10-SOUTHWEST-EVIDENCE.md / TEACH10-WEST-PLANTER.md / TEACH10-EAST-UPPER-2027.md / TEACH10-SOUTH-TIP-2027.md / B033-NORTH-UPPER.md / TEACH10-ROOF-EDGE-2027.md / TEACH10-WEST-APRON-2027.md', '南翼楼西门及花池、南墙西端、东短墙两排14窗和南短墙2窗；北墙东端高窗与局部浅檐肩、东翼屋缘和凸形，西门灰石接道；不推地铁/树遮首层及其他入口。'),
    "B020": ('LECTURE-HALL-B020.md / LECTURE-HALL-NORTH.md / B020-EAST-RETURN.md / B020-NORTH-GARDEN.md / B020-ROOF-PAIRS.md', '西面方砖角门、南玻璃窗带、北面6组窗与灰绿方砖，东北约4.45m东返低墙与北庭实见绿篱/木栅；屋面九对浅色形体，未知具体用途、东上墙和遮挡远段不补。'),
    "B059": ('B059-NORTH-2026.md / B059-EAST-END-2026.md / B059-WEST-END.md / EAST-PAIR-2026.md / EAST-PAIR-HIP-ROOFS.md / EAST-PAIR-DRYING-RACKS-2027.md', '东2楼2026改造后北长墙三排白窗与灰门套、东/西端及原南排窗局部；L形四坡屋面、两楼之间新东西通道与实证侧院晾晒设施，不恢复已拆平房和未知南侧门。'),
    "B064": ('B064-SOUTHEAST-2026.md / B064-EAST-LOWER-REVEALS.md / B064-SOUTH-MIDDLE.md / B064-EAST-LAWN-LOW-TREES.md / EAST-PAIR-2026.md / EAST-PAIR-HIP-ROOFS.md', '东1楼北墙与改造后通道、东南角四轴及牌、南中段16窗和第二灰石门套、东短墙2首层窗；L形四坡屋面、东侧草地两树与侧院；西端及遮挡未核，不恢复拆前外观。'),
    "B024": ('DORM-WEST-9-15-16.md / DORM9-NW-NUMBER.md / DORM9-EAST-UPPER085.md / B024-EAST-LOWER-NORTH-RETURN-EVIDENCE.md / B024-EAST-SE-LOWER-WINTER2025.md / B024-EAST-SOUTH-BEAM-2023-25.md / B024-SOUTH-BLANK113-115.md / B024-HIP-ROOF.md / B024-SOUTH-GRAY-WALK113-115.md', '学9南长墙四排旧窗与独立楼牌、北西角及东上窗、东北/东南低砖脚和东南短梁，南西首空砖据证纠正；红瓦四坡屋顶及南灰步面。北中央高段与首层入口身份未核。'),
    "B026": ('DORM-WEST-9-15-16.md / DORM15-EAST-VISIBLE082-084.md / B026-EAST-UPPERMORE081.md / B026-NORTH-OUTER-EAST-WING081.md / DORM15-NORTH-COURT.md / B026-EAST-ENTRY-WALK083.md / B026-NE-LANE081-082.md / DORM15-EAST-LAMPS083.md / B026-B028-ROOFTOP-COVERS-2026.md', '学15西面楼号与窗、北凹庭、东面北端及外返可辨窗/门/明管，东门横草步道、东北支巷与两具实见矮灯；西侧5屋面顶物。东面中上遮挡、南端及背面其他段未核。'),
    "B028": ('DORM-WEST-9-15-16.md / DORM16-WEST-DOOR.md / DORM16-EAST-SOUTH.md / B028-NE-GLAZED-RETURN085-086.md / B028-NORTH-STAIR087.md / B028-NORTH-STAIR-CANOPY087.md / B028-NORTHWEST-LAWN119.md / B028-EAST-HEDGES-2023.md / B028-EAST-PARKING-2023.md / ZHONGBEI-SOUTH-EXTENSION-2027.md / B026-B028-ROOFTOP-COVERS-2026.md', '学16西墙玫红砖与连窗、西门；北面及东北六层玻璃返角、外梯平台和上灰檐；东侧停车及相邻中北路34.999m黄白四线续段、局部步面绿篱、北西草缘；四长屋面条及北凸体。南外墙其余、遮挡处与实际高度未核。'),
    "B012": ('DORM-17-19.md / DORM19-FACE-LEDGER.md / DORM19-ARCADES.md / DORM19-LINTELS.md / DORM19-NORTH-STREET.md / DORM19-EAST-UPPER.md / DORM19-EAST-INNER-UPPER.md / DORM19-SOUTH-ENTRY.md / DORM19-B1-SIDE-STAIRS.md / DORM19-VEHICLE-ENTRY.md / B012-ROOF-BOXES.md / B012-CHIMNEY-2026.md / B012-SOUTH-COURT-PAVING.md / B012-SOUTH-WING-APRON.md', '南凹庭两侧真实架空、门厅及低位侧梯；北街三段与回墙、外西及东外墙上部、内折局部窗组，多处实际核过；南庭约493㎡及独立南外东翼近段11.62m浅石步带（8.483㎡），屋面凸体与烟囱局部。未核东、西全长及遮挡地层，不定楼层口径。'),
    "B021": ('DORM-17-19.md / DORM-FACE-AUDIT.md / DORM17-FACADE-VERIFICATION.md / DORM17_SOUTH_UPPER.md / DORM17_SOUTH_LOWER.md / DORM17_EAST.md / DORM17_NORTHEAST.md / DORM17_WEST.md / B021-COURT-CORE.md / B021-NORTH-ROOF-2027.md / B021-SOUTH-ROOF-FIELDS.md / B021-EAST-LAWN-BORDERS.md / B021-NORTH-AXES-2027.md', '学17楼牌、西北长墙六宽横轴（照片12可辨z带，14原名义z带保留）及北门厅、东长墙与东北入口折角、南墙上下部、西南转角实证；东侧草带与北院接地；内院核心、两翼可辨屋面形体。其余东折段、屋顶设备用途、遮挡底层未核。'),
    "B022": ('CANTEENS.md / B022-SOUTHWEST-RETURN.md / B022-EAST-NORTH-EAVE095.md / B022-WEST-MIDDLE.md / B022-WEST-DEVICE-EAVE.md / B022-HIP-ROOF.md / B022-SOUTHEAST-COURT.md / B022-STAFF-LIBRARY-PLATFORM095.md', '教工餐厅南面出口、东长墙入口、西南短墙三窗及中段、局部百叶和西/东北设备外檐；四坡屋面、东南院与自助书柜共同台基，北/西其余立面及隐藏设备未核。'),
    "B027": ('CANTEENS.md / B027-WIDE-ROOF.md / B027-NORTH-GROUNDCOVER-2027.md', '清真餐厅东面山墙、灰百叶、偏门小篷及低砖短附翼；两期航片纠正整宽红瓦主屋与短附翼，北侧校方实证苔草内带。南/西/北背墙及实际屋高未核，不复用B030餐厅误认。'),
    "B014": ('DORM-EAST.md / DORM14-NORTH-EVIDENCE.md / DORM14-SOUTH-UPPER114.md / B014-NORTH-NE-MIDDLE096.md / B014-NORTH-NE-LOUVERS096-097.md / B014-NORTHWING-INNER-GLAZING104.md / B014-WEST-UNDERCROFT104.md / B014-INNER-SOUTH-WING-MARCH2026.md / B014-COURT-REAR-DUAL-AC2025.md / B014-ROOF-FIELDS-2027.md / B014-NE-CORNER-APRON096.md / B014-SE-CORNER-PAVING114.md / B014-SOUTH-WEST-2027.md', '夏日广场东侧凹庭、北面首层与东北中层窗/百叶、内庭北翼五排封窗及西返、南翼空调及檐帽局部；东南暖砖、东北接坪、西底部及南长墙近西10.4m四排封窗与首层钢护栏局部；三屋面色区及浅屋缘视觉估配，未核其余墙和完整主入口。'),
    "B015": ('DORM-EAST.md / B015-NE-NORTH-FOUR-LEVELS114.md / B015-CENTRAL-NORTH-STONE-BELT-2025-26.md / B015-NORTH-EAST-BLANK114.md / B015-NORTH-PIPES-2025-26.md / DORM10-EAST113.md / DORM10-SOUTH-VISIBLE.md / DORM10-WEST-ENTRY-EVIDENCE.md / B015-EAST-STAIR-PLANTERS113-114.md / B015-HIP-ROOFS.md / B015-ROOF-NE-PROTRUSION-2025-EVIDENCE.md / B015-WEST-DOOR-WALK-2027.md', '北门红砖与基脚、东北翼四层实证及旧中段五排保留估配，北长墙两条灰饰面及局部明管；西短面挑阳台、西门及其4.8903㎡短接路、东阶双花池、南凹庭局部；红瓦坡顶及东北凸体。尾端低位与真正主入口身份未核。'),
    "B007": ('TEACHING-1.md / TEACHING-CORNERS.md / TEACH1-WEST.md / B007-NORTH-TOP.md / B007-NORTH-MIDDLE-WEST-NEXT-2027.md / B007-NW-WING.md / B007-NE-WING.md / B007-NORTH-RECESS.md / B007-ROOF-2026.md / TEACH1-SOUTH-LAWN-2027.md', '南墙与东、西短面局部；北侧最高窗带18窗、北中退进西三组次排6窗（2019实景，名义18.6m）、西翼北端9窗和东凸翼北面6窗，屋面三处凸体；南墙草土边带；北其余遮挡及东短墙精确分轴未核。'),
    "B008": ('TEACHING-EAST.md / EAST-SIGNAGE.md / TEACHING-CORNERS.md / TEACH3-WEST.md / TEACH3-MATH-CANOPY.md / TEACH3-WEST-WING-NORTH-RETURN.md / TEACH3-EAST-UPPER-2027.md / B008-ROOF-END-BARS.md / TEACH3-SIDE-ENTRY-LOCATION-2027.md / TEACH3-WEST-WALK.md / TEACH3-NORTH-LAWN.md', '南立面及字牌、西门玻璃雨罩、西墙及西翼短折；内东侧门实景位置已纠正、2023东面上两排10窗、两翼北端屋面凸体；遮挡低层及其他开口不推断。'),
    "B009": ('TEACHING-24.md / TEACHING-24-ENDS.md / TEACH2-CORNER.md / TEACH2-NORTH.md / TEACH2-SOUTH-EAST-LAWN.md / TEACH2-NW-UPPER-2027.md / TEACH2-WEST.md / TEACH2-SOUTH-WEST-STAIR.md / B009-ROOF-FIELDS.md / TEACH2-PARKING-EDGE-2027.md / TEACH2-PARKING-NORTH-2027.md / TEACH2-SOUTH-FORECOURT-2027.md', '南院宽檐、学院牌、东草带与东侧窗，西短翼南钢梯；北面短翼低窗及中上5窗、屋面稳定深色区与局部凸形；东停车保守北/东南带与近南坪已核，不增东侧未知入口。'),
    "B010": ('RESEARCH.md / RESEARCH-GARDEN.md / RESEARCH-EAST-UPPER.md / RESEARCH-NORTH-STREET.md / RESEARCH-WEST-STREET.md / B010-EAST-NORTHERN.md / B010-ROOF-FORMS.md / RESEARCH-EAST-SIGN.md', '南面入口、东牌、近东低窗和两侧种植；北街、西墙及东返北段局部四石肋与八排窄窗，三原屋面退台和三处同位凸体视觉估配；其余遮挡墙、未知末端未核。'),
    "B011": ('TEACHING-EAST.md / TEACHING-13-WEST.md / TEACH13-ENTRY-STEPS.md / TEACH13-NORTH-GLAZING.md / TEACH13-EAST-GALLERIES.md / TEACH13-EAST-UPPER-2027.md / TEACH13-SOUTH.md / TEACH13-SW-OPENINGS.md / TEACH13-WEST-UPPER.md / B011-ROOF-SILHOUETTES-2027.md / TEACH13-NORTH-FORECOURT.md / TEACH13-EAST-PARKING-APRON-2027.md', '北、东、西入口及坡道台阶，北门银框玻璃；东八层外廊、东上窗、西上部及西南开口、南墙局部，北前坪及东停车过渡；三实见屋面凸体，遮挡廊后窗和南余段不推断。'),
    "B029": ('TEACHING-24.md / TEACHING-24-ENDS.md / TEACH4-NORTH.md / TEACH4-NORTH-DRAIN.md / TEACH4-WEST.md / TEACH4-WING-ENTRY.md / TEACH4-SOUTH-NARROW.md / TEACH4-SOUTH-TIP-2027.md / B029-WEST-RETURN-ENTRY.md / TEACH4-EAST-WALK.md / TEACH4-NORTH-ROAD-SURFACE.md / B029-ROOF-FORMS.md', '教4南临路小门、东南近角、北凹坡道与雨管、西墙六轴、西翼侧门和高门阶棚；东翼朝南短面两排6窗、东步带及北道路灰石材质、中央6屋面凸形，未核其他跨及隐藏门。'),
    "B065": ('HISTORY-MUSEUM.md / HISTORY-MUSEUM-EAST.md / HISTORY-MUSEUM-NORTH.md / B065-SOUTH-RIBBON.md / B065-NORTH-CLADDING.md / B065-ROOF-TRANSITION.md / MUSEUM-EAST-FORECOURT.md / B065-B066-LANE-SHOULDERS.md', '校史馆西门牌与坡道、东面五窗及玻璃雨篷、北短面横窗暗槽及分层贴面、南墙13.90m双排横窗石裙与浅凹；北屋缘与东侧2凸体、东院及北夹巷接面。未知墙段和真实屋面用途未核。'),
}
# Roof/footprint-only evidence remains C: no verified façade upgrade.
ROUGH_PARTIAL = {
    "B096": ('B096-GABLE-2027.md', '保留原足迹、估顶；多时相实见长向双坡屋顶已纠正，未核高度、用途及外立面。'),
    "B097": ('NORTH-REVIEW-2027-01-02.md', '保留原足迹、估高或通用窗格；四版原生卫片受树遮/暗影影响，未核稳定屋脊、用途或外立面。'),
    "B098": ('B098-GABLE-2027.md', '保留原足迹、估顶；多时相可辨双坡屋形已纠正，未核实际高度、用途、门窗。'),
    "B099": ('B099-ROOF-TONE-2027.md', '保留原足迹及估高；跨时屋面整体青灰色相校正，不把色差当作坡面或实测材料；用途及外立面未核。'),
    "B100": ('B100-GABLE-2027.md', '保留原足迹、估顶；多时相实见长屋顶双坡已纠正，不推断实际高度、层数、用途或门窗。'),
    "B103": ('NE-GATE-LOW-ROWS.md / NE-GATE-PARCEL-STRIP.md / NE-WEST-ROOF-GABLE-2027.md / NE-N2-RED-WALL-2027.md', '原约88×17m粗盒为错误占位，保留隐藏档案；实见两排5低屋与中通道、北侧快递带，北排西段双坡及东段50.1m范围红灰墙面（原32m墙片保留）已核。末端三房准确位置及其余屋面、立面和用途未核。'),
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
        if code in ROUGH_PARTIAL:
            ref, note = ROUGH_PARTIAL[code]
            rows.append((code,name,row["key"],"C",ref,note,""))
            continue
        if code=="B102":
            rows.append((code,name,row["key"],"C","B102-ROOF-EVIDENCE.md","多版本浅灰屋面和足迹已核；高度、立面和模板窗未核，原几何保留",""))
            continue
        if code=="B030":
            rows.append((code,"校医院公共卫生部",row["key"],"B",'B030-IDENTITY-2027.md / B030-WEST-MID-2027.md / B030-EAST-MID-2027.md / HEALTH-CENTER.md / B030-LOW-HALL.md / B030-SOUTHWEST-LAWN.md',
                         '2016–17校方双锚与2025–26现用确认校医院公共卫生部；原OSM同名、B030与B031门诊分离；四坡红瓦低屋、南入口/坡阶及西中三窗、四石柱与百叶，东中两窗及三浅柱，西南草缘。其余遮挡墙段、东门罩尺寸和高度未测绘。',""))
            continue
        if code=="B032":
            rows.append((code,"海业楼（海业商务发展中心）",row["key"],"B",'B032-RECHECK.md / B032-EAST-UPPER-2027.md / B032-SOUTH-UPPER-2027.md / B032-STREET-TWO-STOREYS.md / B032-ROOF-PROJECTION.md',
                         '校方图/登记核名；2019–23街景校正两层名义屋面9.30m，北街10组、东北切角4组、东短面3组及南墙东段5高窗；局部屋面凸体，两期证据视觉估配。遮挡首层门铺、南西余段与具体用途不猜。',""))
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
    rows.append(("B013",b["name"],b["key"],"B",'DORM-17-19.md / DORM18-EAVE.md / DORM18-SOUTH.md / DORM18-UPPER.md / DORM18-EAST-CROWN.md / DORM18-EAST-RETURNS.md / DORM18-SOUTH-CROWN.md / DORM18-NORTH-COURT-SUPPORT.md / DORM18-CANOPY-ROW.md / B013-WEST-ROOF-BLOCKS.md / B013-NORTH-FACADE-2027.md','南、东两向阳台、冠部与返墙局部、南门及北庭承托；按档案檐高55.70m校正，西翼3实见屋面体；北退墙11.20m宽的66片中高玻璃、两北翼端22窗及白层带实景已核；北侧低层、内折余段及外西墙未核，仅保留指定西界外单栋，不扩大西区地面。',""))
    health,=[b for b in full["buildings"] if b["key"]=="w436059505" and b["name"]=="中国地质大学校医院"]
    assert "B031" not in {row[0] for row in rows}
    rows.append(("B031","中国地质大学社区卫生服务中心",health["key"],"B",'HEALTH-CENTER.md / HEALTH-NORTH.md / B031-HIP-ROOF.md / B031-SOUTH-CANOPY.md / B031-SOUTH-UPPER-REVEALS.md',
                 '西界外指定单栋门诊楼：青玻璃东端、南返红砖翼、北立面及南上两排7处真浅凹窗、南玻璃雨棚；红棕四坡屋面。未核西、北其余遮挡，不并入B030公卫部或外部地面。',""))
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
