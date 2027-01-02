# 摇篮路东段 · 金石坪近教4的实见黄虚中线

原 `YAOLAN-EAST-ROAD.md` 只复原局部黄色边缘标线，未复原车行道中部虚线。新取得2026年独立校方照片并回核三处已定位全景的道路面，明确这一小段有黄色虚中线，而不是凭通行道路一般规范补画。

## 同位证据与现状边界

- [经管学院2026-08-12返校报道](https://sem.cugb.edu.cn/c/2026-08-12/855699.shtml) [原图312867.jpeg](https://sem.cugb.edu.cn/upload/resources/image/2026/08/14/312867.jpeg)，1080×721，SHA256 `ff57a0582cc0622854bae35138ef27549eb9856185326be572e402db0c1e947b`。左为红砖教学楼与白灰杨树，右为金石坪红座宽厚矿石、绿篱和操场蓝色篮球架；近处明确看到黄色虚中线与两侧旧黄边，远处仍可辨连续虚线。右近景宽厚红座石外形及紧邻入场口与既有045展位（模型x323.94m）相符，朝向东；不依据照片猜测标本种类或厘米级拍摄点。横幅对应此次2006届20年返校，不将图片存储路径日期当拍摄日。照片上人物、车辆、横幅均不建。
- 独立校方全景 [045/63820764 b](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820764/imgs/mobile_b.jpg)、[046/63820765 b](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820765/imgs/mobile_b.jpg)、[047/63820766 b](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820766/imgs/mobile_b.jpg)，分别SHA256 `6dee95b490f55986f9e94d61eb054e22799ca07a47de6aac32fe09042af1d3ee`、`d605e513857f6e788fd82df823e2333c76768ebaa0351e5e8cb6356b2ff19ce7`、`f8da54aa97f0c429513f515361146ea47dc62dccaee98d57d35ca54acad37985`。三站原生2500²可以清楚看出道路中部**虚黄线**，不是缘石漆。045 f面为相邻大矿石、046 f面为低形矿石，047 b面包含教4西端及原北支巷，地标独立锁定本次局部。既有金石坪位置拟合详 `JINSHIPING-EAST-FIVE.md`，约x311.31、323.94、337.71，非实测。
- [2025-09-01校方迎新](https://www.cugb.edu.cn/xynews/49267.jhtml)原照片01151808820n、0115204645uu亦有清晰黄色路面虚线；未定位到准确同一线段，仅作颜色旁证。
- [2026-08-29本科迎新、9-07团委报道](https://bm.cugb.edu.cn/twx/c/2026-09-07/856712.shtml)的[314300.jpg](https://bm.cugb.edu.cn/twx/upload/resources/image/2026/09/07/314300.jpg) SHA256 `533b72614d53bded57e915637803f63489ad9f42fc790171345233338b858454`，可见另一机位的运动场侧、红砖近楼相对的主路白虚线与白箭头。报道文字仅称摇篮路，无确切画面锚点识别该白线是否是本次近045段后期重划，故不主张全路仍统一黄色，也不把不明确的白箭头按学校道路规范建入。此次严格保留照片明确定位的2026-08黄虚线视觉时相；新件独立可编辑，可在取得同位新照片后单独换色或隐藏。模型不作为当今道路交通管理依据。
- [Esri World Imagery 198503/431582](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/19/198503/431582)、[431583](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/19/198503/431583)及Wayback34007/49999同位原图既有核实。current两片 SHA 3a0066bcd8d2dffedcea586b2ea4d0ab206b497625781724e0bd2b0c75e1d7ef、ba0715a5e3d9bbd0e2f345c082ed39d0a1d548ee268b4c736e2932838a2f3b74，34007列431582 SHA ea83eb6cbbde45417df858bd6b4d999c86d95a75525de891d76ddd840ff929de，49999列431582 SHA a80453d231e275be02a6ad0cf0a186960e41c3df847c665afde13cfcff3f8775。同位道路轴、教4、体育场边关系明确，冠影下亚米线宽和颜色不可辨；不以放大影像冒称测量。航片拍摄早于2026-08；只作空间锚。

## 模型范围

仅在既有摇篮路东段真实连续沥青面内，x315.8..348.6m中段添加五段独立可编辑黄色虚线薄面，沿原 w244249229 两侧边界推算真实中轴，宽0.13m、每段3.2m、节距7.4m为近照尺度估配而非实测线界。逐顶点实际旧道路射线加1.5mm显示偏差，不改变原道路材料/宽度/标高和已建黄边、五处支路、石缘、树和红座矿石；不添加新道路或箭头，不再触碰已经整合的教4北院及东门绿地。沿用原黄缘已有材质，不复制校方原图或分发照片。入口 `apply_yaolan_midline_2027(scene,layers)` 在旧东段连续路面之后，重开用 `check_yaolan_midline_2027(scene,layers)`。完整整校原验收继续调用原 `check_yaolan_east_road`，本轮没有删除旧断言。

## 原生保存与冷重开

正式15实际发布模型选择性append原东段道路集合、原西道牙、周边真实旧地及原父链；142个旧对象实际另存为旧夹具并独立读取，再进行新组件生成。旧夹具SHA256 `8b34645bb222c061c2b546d6e2ba905b3d174e390e33b5860e1025f401ae8da9`；实际保存候选SHA256 `c2edafda2fc80873967dd98543ad16c15f5511efd671e117b8d5226cacdda571`。Blender4.3.2实际 apply 和独立新进程 cold check 全部exit0；142件旧对象的世界矩阵、原始mesh二进制、材料槽/父级/显隐/修改器签名保持（0 mismatch）。5个可编辑薄面，实际涂线总16.006m、内带跨度32.8m；90旧道路顶点支持、40新涂面中点物理射线、80夹侧原路与10间断净空控制全部通过。全部旧东段原 `check_yaolan_east_road` 两次均原样通过：924道路面探针、3696横向净空、150坡口检查、46保留西路缘、原东段范围144.18–512.78m。完整校区与其他场景由根统一检查。本轮实际没有编辑旧路网格与原黄边，不包含其他模型或照片。
