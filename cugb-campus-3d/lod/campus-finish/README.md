# 北地学院路校区 · 国际会议中心及以东 · 可编辑总场景

[输入范围、照片与地图说明](../CONFERENCE-EAST-SCOPE.md) · [体育馆照片参照及室内模块](../panorama/README.md)

打开 `cugb-campus-integrated.blend`，默认是东段室外主场景。顶部的 Blender 场景选择器可打开体育馆各独立室内。B005 建筑对象也保存可打开的室内名称，文本编辑器中可查看「北地东段 · 场景和楼栋索引」。所有室内和室外对象可编辑，不需要插件。**本交付没有视频、关键帧或运镜。** 俯瞰和人行视角只用于静态审阅。

- **范围**：保留 B023 国际会议中心整栋和以东区域，[第37版按两张截图移除西南、南侧校外地块](SCOPE-CORRECTION-V37.md)，保留 46 个校内建模楼栋，包括先前两处单栋例外学18楼 B013 与社区卫生服务中心 B031。仅更新模型范围，不主张确切产权线。
- **建筑**：重点地标依校方外观及全景参照，其他建筑从地图轮廓和已知高度资料建模。未确认的窗格、檐口等不是现场实测。图书馆依据校方全景补弧形门厅与彩绘台阶；体育馆重做银色拱檐、斜肋玻璃幕墙、石材门廊和彩阶，原内部各场景照旧。依[校方全景附带平面图](https://www.cugb.edu.cn/pano/qjxy/b/)复核：B105 是地调楼（教14楼）；底图曾重复标成地调楼的 B019 实为探工楼（教12楼）。B011、B008 也改用校方主楼名。底图轮廓和档案编号不动。
- **景观**：道路走向、场地和广场所在位置沿用底图。主路两侧树群与花园补充了不同高度、外形的树和低矮绿篱；树木位置、密度以及小品属于理想化处理。东门用 062、061、060 及侧路公开全景重做石板坡口、圆形嵌石、内侧绿岛、黄线、灯柱和刷白树干。临学院路沿实际地图车道，不再用大矩形沥青补片。尺寸和逐树位置仍属视觉估设。中北路按全景机位 6664833–6664837 复原两黄两白中心线、斑马线、彩色过街边和黄黑减速带，主路仍沿 OSM 线形。
- **室内**：独立可编辑房间与室外主场景放在同一个文件中。游泳池尺寸、泳道和羽毛球场数量采用[校方规格](https://tyg.cugb.edu.cn/cggk/cgjj/)；未取得实测总平面和楼层标高的部分仍保留局部坐标，未假设已经完成真实建筑剖切配准。
- **影像**：Sentinel‑2 是可开关的定位参考，不作近景材质。校园和体育馆原始全景不提交到此仓库。

## 校徽按实景区分新旧

[教3楼号牌实渲](teaching3-crest.jpg) · [篮球馆新版实渲](gym-crest-2026.jpg) · [点位与复现](SCHOOL-CREST.md)。教2、教3、教4、教12楼的五处蓝白号牌用校方新版盾形校徽，教12楼内纹按同版号牌推定。另补[教13楼北门牌](TEACH13-NORTH.md)，并[精修科研楼南墙东侧牌](RESEARCH-EAST-SIGN.md)，原西牌不动。体育馆篮球馆依据[2026 年馆方实拍](https://tyg.cugb.edu.cn/upload/resources/image/2026/03/24/301499.jpg)，使用[可编辑的中场新版漆面](GYM-CREST-2026.md)，不沿用早期全景里的旧圆图样。逸夫楼高墙采用[现行新版盾徽](YIFU-CURRENT-CREST.md)，旧圆徽只作历史对照。不把临时围挡或学院自己的标志当学校校徽。

[冬旭广场像旁卷臂灯](DONGXU-LAMPS.md)及[教2、教3之间灰石板短段](TEACHING-LANE-2026.md)已按后勤原照修正。淼园中西段一组[折角木格廊架](MIAOYUAN-PERGOLA.md)也按官方全景补齐，其他未能定位的平台和水系不复制。

[图书馆平台双侧楼梯](LIBRARY-TERRACE.md)按多站校方全景补齐东、西两侧的台阶、平台、石扶手与下层门窗和栅栏。原中轴彩绘大阶及正门不变。[北墙西段](LIBRARY-NORTH.md)只替换校方全景可交叉验证的局部窗组，遮挡段和屋面保留旧示意。[西北转角石肋](LIBRARY-RIBS.md)补五道石肋，窄窗只做在可辨的朝北短折面。

[校方新闻与实景原图索引](CAMPUS-NEWS-SOURCES.md) 收录建筑改造、场馆和校园景观的有用资料，明确材质或位置尚不能实证的条目。

[综合教学楼西侧高挑廊](TEACH13-WEST-UPPER.md)补五道挑板；四道可辨栏杆分别建模，遮挡处不补画，三个入口均保留。

[综合教学楼北、东门台阶](TEACH13-ENTRY-STEPS.md)各修成八级，西门台阶和坡道不变。 [学19楼东西两翼的底部架空](DORM19-ARCADES.md)按校方全景改为真实贯通的柱廊，中央门厅与两端围合不动；[B066 西立面](B066-WEST.md)仅补有图像依据的窗带及出入口。

第 35 版新增[综合教学楼东面八层外廊](TEACH13-EAST-GALLERIES.md)和[学17楼北长墙、北门](DORM-FACE-AUDIT.md)。另对[学19楼两处架空过梁](DORM19-LINTELS.md)去除遮掉旧窗后留下的窗框残段；[教13北主门](TEACH13-NORTH-GLAZING.md)复原五组银框玻璃双扇和上亮窗，保持八级石阶不变。[海业楼](B032-RECHECK.md)仅核身份，不用已关闭的旧店门面重画现状。

第 36 版按两面实景重建[中北门门廊](MID-NORTH-GATE.md)和[门内西侧银杏树列](ZHONGBEI-GINKGOS.md)，并以[收折剪叉栏与抬杆](GATE-HARDWARE.md)复核开启示意下车行、人行贯通，同批补[学19成府路北面](DORM19-NORTH-STREET.md)和[教13南墙西端窗组](TEACH13-SOUTH.md)，窗墙被遮挡的其余南段保留旧体量。[东门石牌题字](EAST-GATE-LETTERING.md)按校方墨稿和实拍校正，保持两翼由外向中轴的实际阅读方向；南弧翼内侧补[实景浅灰固定格栅](EAST-GATE-FIXED-SOUTH.md)，中央通行口保持，隐藏旧球篱以保持铺面贯通。东北门及其他边界无改动。冬旭广场仅细化[三个已有草岛的短草、色差及边缘](DONGXU-SWARD.md)，不改变铺装和树位。另细化[东门14株阔叶树冠及学10楼北侧银杏](EAST-TREES-B015.md)。

第 37 版按实地说明细分[东北门两排平房与中间通道](NE-GATE-LOW-ROWS.md)，在[北排以北原小路](NE-GATE-PARCEL-STRIP.md)补了部分快递棚与取件架，未猜画尽头三间未定位建筑。更新[校史馆前和学10的银杏](GINKGO-PLACEMENT-REFINEMENT.md)。

[成府路东口西侧两幅道路校准](CHENGFU-APPROACH.md)：只更新影像边线清楚的取样段和相邻回接，分开保留南、北两幅车行铺面及中央间隔。

## 可复现构建

在 `cugb-campus-3d` 下运行。默认只输出可编辑 Blender 文件，不渲染静态图：

```sh
blender -b --factory-startup --python-exit-code 7 --python lod/campus-finish/build_integrated.py
```

检查俯瞰与人行视角时才附加 `-- --views overview walk gate library sports junction`。输入是已提交的东段室外工程和体育馆各个室内工程，室内源文件路径可用 `--interior` 替换或追加。

底图地理要素 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，按 ODbL 使用；随附卫星定位层含经处理的 Copernicus Sentinel-2 数据（2026）。室内视觉参照来自[校方体育馆全景](https://www.cugb.edu.cn/pano/tyg/)，工程不含其原始照片。

## 最终验收

Blender 4.3.2 重新打开验证：当前范围内 46 栋（含学18楼、社区卫生服务中心两处例外）、17 栋明确剔除，体育馆官网 21 个场景 ID 全部有对应的可编辑室内，未发现外部链接库或动画动作。大厅的多个视角不是多个物理房间。模型中的名称、场景编号与公开来源可在 Blender 内检查。

```sh
blender -b lod/campus-finish/cugb-campus-integrated.blend --python-exit-code 7 \
  --python lod/campus-finish/verify_integrated.py -- --rooms 21
```

楼名对应的对照范围、官方校园平面图源及拟合残差可查 [verified-building-names.json](verified-building-names.json)。用 7 处已确认地标对齐示意图，仅用于对照楼名，不作为精确测绘。各楼所核立面和仍属估设的部分列在[逐栋精度表](BUILDING-DETAIL.md)。

### 第25版：教12楼实景字牌

[西北入口蓝白牌实渲](teach12-sign.jpg) · [全景证据与复现](TEACH12-SIGN.md)。独立活字只做可读的「教12楼」与「12」，盾徽按同版标牌对照，其他不可读小字不猜。东1楼南侧按[校方月季记录](EAST1-ROSE.md)补理想化花带，不改道路或北侧2026通道。

### 第24版：西运动场

[看台与跑道鸟瞰](west-field-track.jpg) · [看台](GRANDSTAND-B095.md) · [跑道](WEST-TRACK.md)。新看台保留原占地；波浪棚和分色座席取自校方照片。环形红跑道和足球场标线沿原球场中轴拟合，不是实测或比赛认证，东侧主足球场未改；其西邻红底四块绿地见[东操场西侧场地](EAST-FIELD-COURTS.md)。

### 第23版：教10楼西门与测试楼东门

- [教10楼西门](teach10-west.jpg)复原红砖、玻璃和两块可编辑中文字牌；[证据与复现](TEACH10-WEST.md)。
- [测试楼（教11楼）东门](testing-east.jpg)复原低部窗与入口，蓝色牌底留空，不猜全景看不清的字；[证据与复现](TESTING-EAST-B025.md)。两栋均只细化实证方向。

### 第22版：阶梯教室、东1/东2通道和冬旭广场

- [老阶梯教室](LECTURE-HALL-B020.md)：重建[南面窗带](lecture-south.jpg)和[西面角门](lecture-west.jpg)。北侧后续以[两向实景补核六组窗](LECTURE-HALL-NORTH.md)；东侧未核。
- [东1与东2](EAST-PAIR-2026.md)：以校方2026年9月改造后资料做新通道和相对外立面，见[实渲](east-passage-2026.jpg)。另按同批实照精修[东2北长墙](B059-NORTH-2026.md)，不改通道和屋顶。
- [毛泽东像和石台](DONGXU-STATUE.md)依正、斜两面公开全景重做衣摆、台座和前阶，并保留旧稿作为对照，见[广场实渲](dongxu-statue.jpg)。另修正[25栋粗模接地](ROUGH-EVIDENCE.md)，原屋顶、占地和已有建筑名称不变。

### 第21版：社区卫生服务中心

[东端青玻璃门厅与南立面实渲](health-center.jpg) · [来源及复现](HEALTH-CENTER.md)。经校方全景与北京12345地图交叉定位，本次加入的是学18楼南侧的 B031；另一个同名地图足迹 B030 只保留未确认粗体量。不包含医疗室内，只在楼前补局部理想化铺地，其他道路和树木照旧。

### 第20版：宿舍精修与几何校对

- [学16楼](dorm16-west.jpg)、[学9楼](dorm9-south.jpg)、[学15楼](dorm15-west.jpg)由粗体量升为局部实景外观，详见[立面证据和复现](DORM-WEST-9-15-16.md)。原足迹不变。
- [教2楼东南转角](teaching2-corner.jpg)按全景补可编辑的两扇外开窗，接好转角石带；独立验收发现悬空步道，已补基座而不动饰面顶标高。[验收方法](TEACH2-CORNER.md)
- [综合教学楼西门](teaching13-west-access.jpg)的斜栏杆改为逐根插入楼梯踏面和入口平台；独立检验 12 根立柱，保留原坡道与五级入口台阶。

### 学17楼西侧的两座餐厅

教工餐厅 B022 的[南出口](staff-south.jpg)与[东入口](staff-east.jpg)是不同的门。前者退入两翼平檐之间，有台阶和两片短坡；后者沿两侧草坪中的石道接路。[清真餐厅 B027 东面](canteen-east.jpg)的百叶山墙、偏轴窄门和低砖附翼单独建模。未核的背面与屋顶仍为估设，未复原内部。

用 `--views staff-south staff-east canteen-east` 渲染三张静帧。重开检查原楼栋四角、门贴、坡板、窗网、接路和六片玻璃门的无遮挡视线。[全景位置、估设与复现说明](CANTEENS.md)

### 教2与教4东面

[教2东短面](teaching2-east.jpg)补红砖窗列、灰色基脚与侧步道；[教4东南角](teaching4-east.jpg)复原可辨窗、窗台和落水管，树遮处不假定开口。原有门廊和字牌不动。[依据与验收](TEACHING-24-ENDS.md)。

### 教1楼与教3楼转角

[教1楼东端短墙](teaching1-east.jpg)对照全景做浅石套、竖格窗与外机，不猜入口。[教3楼东北侧入口](teaching3-northeast.jpg)补玻璃雨篷、扶手石阶及蓝白楼号。见[逐处复现与验收](TEACHING-CORNERS.md)。另依[校方冬旭广场记载](https://www.cugb.edu.cn/xynews/43236.jhtml)将东门内原示意雕塑标为「冬旭广场毛泽东像」；第22版的重建见上文。

### 科研楼东南底座与绿化

[有据可核的近景](RESEARCH-GARDEN.md)补东侧近处三组窗和石墩，不外推整面；东侧苔草、北侧鸢尾只按校方绿化分区作理想化摆放。[东南近景](research-east-garden.jpg) · [北侧鸢尾](research-north-iris.jpg)。

### 学17–19楼

[逐栋范围、来源和复现](DORM-17-19.md)：[学17楼](dorm17-southwest.jpg)的西南折角、阳台和[首层楼号牌](dorm17-base.jpg)，[学18楼](dorm18-southeast.jpg)的南东阳台与浅色栏格，[学19楼](dorm19-court.jpg)的南凹庭和两端开敞阳台。此宿舍批次仅恢复学18楼，其他西区地物不随宿舍恢复。可复渲染 `dorm17-southwest dorm17-base dorm18-southeast dorm19-court`。

### 综合教学楼西面

教13楼（B011）西面补做三道可见的悬挑走廊、玻璃门、浅石雨篷、跨五级台阶的入口平台及独立坡道，未添加看不清的门号或更高层窗。既有北、东入口和地图轮廓不变。[依据及复现](TEACHING-13-WEST.md) · [西侧实渲](teaching13-west.jpg) · [西门接地实渲](teaching13-west-access.jpg)。

### 夏日广场旁的学14楼、学10楼

[学14楼西向凹庭](dorm14-court.jpg)保留五层红砖窗列、显著的翼端封窗与可见玻璃入口；[学10楼北面](dorm10-north.jpg)细化灰色窗框格、蓝灰石脚与深色门头。两栋仅细化有证据的方向，正门属性与其余立面不推定。见[全景来源及复现说明](DORM-EAST.md)。

可选 `--views dorm14-court dorm10-north`。验收重开后检查原楼栋 ID、42 + 37 个原生网格、两栋各五排玻璃及独立静态相机，保持原 55 栋及 21 个体育馆室内。

### 教5楼与东门轴线

[教5楼 B006](TEACHING-5.md)从[东门中轴](teaching5-axis.jpg)看，两翼向前、[中段后退](teaching5-court.jpg)，上部四排窗下用红棕窗裙和浅色方芯。[东面正门](teaching5-entry.jpg)四根石柱后有三对玻璃门；[院名](teaching5-name.jpg)按可辨的 11 个字分别手绘，不补模糊的落款。[北侧次门](teaching5-north.jpg)的石阶接花园南沿，向两端连回原有路面。西、南侧与屋面没有实测。

校方旧配图有屋顶双语红字，学校全景和 2025 年照片没有，故只保留立杆，不改东门两翼校名。可选 `--views teaching5-axis teaching5-court teaching5-entry teaching5-name teaching5-north`。重开核验两处入口、雕像两侧可见的上窗、东门原 12 字及 3,556 处路面与踏步高程。

### 逸夫楼与教1楼

- **[B017 逸夫楼](YIFU.md)**：[两翼](yifu-south.jpg)共用同一原档案。[长翼南门](yifu-west.jpg)绘出「逸夫实验楼」五个独立曲线字；[短翼南门](yifu-east.jpg)是两根石柱和悬挑玻璃雨篷。两处台阶连回同一条原步道。[转角月季与花台](yifu-roses.jpg)作理想化处理。西端和北墙有局部实景参照；东墙、屋顶未测绘；南向高墙新版盾徽和玻璃格已按现行原照复原，比例为视觉估设。校史馆仍只在 B065。
- **[B007 教1楼](TEACHING-1.md)**：[面向森园的南立面](teaching1-south.jpg)有暖砖竖墩、浅灰高框和圆角窗裙，[近看首层](teaching1-path.jpg)可见菱格、直格与外机支架。院系写在建筑档案内，不猜门牌或门的位置。西端只延续体量，其余面未逐一核实。

构建可选 `--views yifu-south yifu-west yifu-east yifu-roses teaching1-south teaching1-path`。重开验收逐字检查逸夫楼门楣，并在步道、踏步及侧坡采样 4,044 点；教1楼从网格核算四排共 96 个窗玻璃单元、48 块窗裙。数字用于复验模型，不作为现场实测数量。

### 综合办公楼（行政楼）

[方位与参考资料](ADMIN-B018.md)把校史馆与图书馆之间的 L 形楼体对应为 B018。主入口在[朝向图书馆的东面](admin.jpg)，不是原先示意的南面。按校方照片及多处全景复核[玻璃雨篷、三对门、台阶和北向坡道](admin-door.jpg)、[南面楼牌](admin-sign.jpg)及[西侧内院](admin-court.jpg)。四块蓝牌共 20 个可编辑手绘字，圆记内部和无法读清的小字留空。北端及屋顶未测绘。

构建可选 `--views admin admin-door admin-sign admin-court admin-west admin-wing`。总验收检查原六个轮廓点、东侧 17 组及南侧 8 组窗轴、内院 12 组窗轴、南面逐字可见性、928 处高程和 9 条通行射线。

### 餐饮中心与科研楼

- **[B036 餐饮中心](DINING-B036.md)**：[北门](dining-north.jpg)有四级踏步、多联玻璃门和装在水平格栅上的「地大餐饮中心」六枚独立活字；夏日广场一侧保留红砖横窗和灰百叶，东南圆弧改为三排上层弧窗、首层柱廊和石阶。门头采用随工程打包的开放替代字体，并非校方原字。背面未测绘，未推测被遮挡的门牌、店名或室内。
- **[B010 科研楼](RESEARCH.md)**：校方平面图标作「综合科研楼」。[南立面](research-front.jpg)按实拍和全景做出双竖向玻璃带、三排基座开口及八排上窗；[主门](research-entry.jpg)经三阶踏步和接坡连到现有道路。[东南角](research-corner.jpg)展示立面过渡，其他侧面、背面和屋顶仍为低细节示意。窗排不作为总层数依据。

两栋都保留原始地图编号，旧罩面可恢复。构建时可选 `--views dining-north dining-plaza dining-south research-front research-entry research-corner`。总验收用射线从北侧逐字检查六枚活字、从广场检查三排上层弧窗是否可见，并查首层柱脚、柱顶和柱间通廊；另核对科研楼上部 112 扇窗，并在五条线上检查路缘接坡和台阶，共 1,782 处地面采样。

### 教学楼

主装配保留教3楼（B008）和综合教学楼（B011）的入口及立面。另按[校方全景与楼号证据](TEACHING.md)重建探工楼（B019，教12楼）的北入口、转角折窗和方砖分带，以及地调楼（B105，教14楼）的玻璃雨篷、坡道和南端底层通道。网格挂在各自原楼栋下，仍计为原有楼栋。门牌字形为简化示意，构件尺寸不是测绘值。

[教2楼和教4楼的逐栋证据](TEACHING-24.md)区分两种不同的入口。[教2楼南院](teaching2-court.jpg)是宽檐、砖墩和多联深框门，学院牌用中英文；[教4楼临路面](teaching4-poplar-after.jpg)是窄窗、深色勒脚和小型斜撑玻璃门罩，遮挡的学院英文不补，门沿墙的位置是估设。可选 `--views teaching2-court teaching4-road`。两楼新增 7 项可编辑文字，替代字形和许可随模型打包。全场共 5 套内嵌字体，验收时核对其内容与仓内字型文件一致。

总验收同时核对六栋编号和可编辑网格，并用双向射线检查教14楼底层可穿行、相邻墙体不穿透。可从静态视角检查[教12楼北面](teaching-12-north.jpg)、[东北角](teaching-12-angle.jpg)、[教14楼东门](teaching-14-entrance.jpg)和[南端通道](teaching-14-passage.jpg)。

### 摇篮路 · 教4楼前

[同机位修复前](teaching4-poplar-before.jpg)与[修复后](teaching4-poplar-after.jpg)可对照右侧树冠。只给教4楼前原有的四株杨树接枝，在原叶簇中心实例化带叶柄的折叶。枝形属理想化设计，树位、树池、路和楼体不动。重开验收检查 1,120 处枝梢连接和其余 77 株的 21,560 个实例位置。

可在 Blender 中展开「教4临街 · 四株杨树的接枝与叶柄」逐株编辑。[几何核验与对照设置](YAOLAN-B029.md)记录了如何临时恢复旧外观；总装已包含这一步，无需重复执行。要从已保存的总装复渲同机位，可运行：

```sh
F=lod/campus-finish
blender -b "$F/cugb-campus-integrated.blend" --python-exit-code 7 \
  -P "$F/refine_yaolan_b029.py" -- --out "$PWD/review-teaching4-poplar" --preview after
```

### 中北路与校史馆前步道

从摇篮路口到校史馆北侧，沿原车道接通[两侧人行道、低栏和树荫](zhongbei-street.jpg)。原横穿路口的路缘改为降坡，南侧减速带移回过街前。保留三道原斑马线，按全景手工重画灰白色[「礼让行人」与自行车标线](zhongbei-marking.jpg)。依据与估设边界见[中北路的五处全景和衔接说明](ZHONGBEI.md)；路字是独立笔画轮廓，不要求安装中文字体。

构建时可用 `--views street front branch marking` 检查行车方向、树荫下步行视角、支路与路面字形。静帧只用于审阅。总验收会抽查 1,670 处步道高程，另核对 36 处馆前墙边接口、斑马线与路缘开口。24 株树及非机动车为理想化布置，未按单株、单车测绘。

### 校史馆

从中北路面向东看，[西立面](museum.jpg)的灰色错台下是[铜色双扇门、雨篷和短坡](museum-door.jpg)。[竖排「校史館」](museum-sign.jpg)逐字按校方近照手绘为有厚度的 Bézier 曲线，不以通用字体代替，也不是校方原稿。其余三面、屋顶和未测尺寸均为示意。照片、全景机位及取舍见[校史馆来源说明](HISTORY-MUSEUM.md)。

可选 `--views museum museum-door museum-sign`。重开时检查三字顺序与朝向、9 处字内留白、两视角逐字可见性，以及 543 个入口接地采样。

### 夏日广场

根据[夏日广场照片](https://www.cugb.edu.cn/xyfg2/39115.jhtml)及[校方介绍](https://www.cugb.edu.cn/xynews/43236.jhtml)，将统一铺纹替换为浅色石板与炭灰方格带。南侧廊架用红褐细双柱、暖棕梁、可编辑紫藤，以及座椅和树池表达。外轮廓沿既有 OSM 广场地块，构件尺寸、石色和植物个体均为参考估设，不是测绘值。原照片没有嵌入模型；可在 Blender 的「夏日广场精化」集合按部件类别编辑。[南北向深石带的相对宽度](SUMMER-PLAZA-PAVING.md)另有两期现场照片复核。[平台高差和东、南两侧局部台阶](SUMMER-PLAZA-LEVELS.md)按校方地面全景复核，石带平面格局不变。重生成时添加 `--views plaza` 可渲染静帧。

### 国际会议中心

[外立面复建证据和边界](CONFERENCE.md)涵盖西入口、南楼柱廊、北楼门厅和东侧立面。旧概念构件保留但隐藏，新网格可逐组编辑。整栋 B023 仍在原轮廓内，不扩建西区，也不推出未核实的室内平面。`--views conference conference-east` 可选择两张静态验收视图，无动画。


### 东门与教3楼字牌

[东门两翼实渲](gate-signs.jpg)的十二枚立体字各由独立可编辑曲线构成。校名可辨的手工曲线按 2025 年现场照片近似重构，并与校方视觉识别手册核对，**不是校方原字库或原版矢量**。南、北翼各由外向内读“中国地质大学”，字形自身不镜像。教3楼的[蓝白楼号牌](b008-signs.jpg)及[信息工程学院门牌](b008-info-signs.jpg)分别保留可编辑字、底板和叠层，其字体明确为已打包的 SIL OFL 1.1 替代子集。数理学院字样在照片中被遮挡，只做已证可见的金属底牌，不猜写文字。参照图、可辨认的字距与估设尺寸详见[字牌来源及复现说明](EAST-SIGNAGE.md)。

构建可选 `--views gate-signs b008-signs b008-info-signs` 输出三张静帧。总验收检查 12 枚东门曲线、5 项可编辑正文、14 个牌面网格和两套已打包的字体，不新增楼栋、不引入外部字体依赖或动画。

## 下载完整 Blender 场景

完整生成物只发到 [GitHub Releases](https://github.com/isarmg/temp/releases)，不再把大文件提交到源码分支。下载校园发行版附带的 `cugb-campus-integrated.blend`；自动发行版也附有 `SHA256SUMS`。已发布的 [v51](https://github.com/isarmg/temp/releases/tag/cugb-campus-v51) 仍然可用。

`main` 的校园文件更新会触发 **CUGB Campus Release**：用仓库内的输入和 Blender 4.3.2 构建，重新打开整场验收，通过后自动以源码提交号发布。五个小型场景输入继续保留在源码中。

东操场南侧独立网球设施的三片实景划线见 [EAST-TENNIS-COURTS.md](EAST-TENNIS-COURTS.md)。

[摇篮路斜路口北侧导览及局部灰铺](YAOLAN-MAP-SIGN.md)：两机位对位后新增原生可编辑校名、薄箱和17.5米连续灰砖铺装，不修改车道宽度或其余楼体。

[摇篮路两处树池细化](YAOLAN-TREE-PITS.md)：沿用原树和道路，仅按已核近景增加浅石边框、卵石、局部白灰树干，保持原人行动线。

### 教工餐厅东侧室外自助图书馆
[取证与完整验收](STAFF-LIBRARY.md)：依据校方公开名称和两个独立全景视角，在既有棚下柜体上补蓝色侧板、操作面、玻璃窗、横梁及红色可编辑名称。保留柜体落位、草坪、原入口及道路，不新增楼栋。

### 学16楼西门灰砖前庭
[三站实景与模型验收](DORM16-FORECOURT.md)：把原来穿入北翼的统一沥青支路纠正为灰砖前庭并在北翼处按原足迹收窄；原楼、台阶、绿地、主路及南端保持，三把黄漆座椅沿草边估配；北端灰砖实体沿主路南缘精确接合、移除旧沥青重叠帽。

- [磊园北入口步道及草岛](LEIYUAN-NORTH-WALK.md)：按两站核证暖灰砖、低木栅和西侧灰白景石，与现有步道和停车侧接合，不改主路。
