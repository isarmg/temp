# 西运动场看台 B095 · 波浪棚及分区座席

- 定位：校方[田径运动场简介](https://www.cugb.edu.cn/xyfg2/39104.jhtml)说明西运动场设有看台。地图 B095 [w1046049776](https://www.openstreetmap.org/way/1046049776) 是西足球场的西缘长体量。校方[旧航拍](https://www.cugb.edu.cn/u/cms/www/202008/18091704tt6r.png)可辨东部多球场、西侧跑道和看台的相对位置，不把旧航拍当作现状棚架证据。
- 近况：校方[2026秋季运动会报道](https://www.cugb.edu.cn/xynews/52635.jhtml)的[看台正面](https://www.cugb.edu.cn/u/cms/www/202611/01143452m4f7.jpg)及[红座近景](https://www.cugb.edu.cn/u/cms/www/202611/01143103059r.jpg)支持现状浅色波浪拱棚、浅色构架、浅灰台阶、蓝—黄—红—黄—蓝色序，以及分排独立红色低靠翻边座（不是喷涂块）。不建运动会横幅、旗、观众或临时设施。
- 对向交叉：[学院路校园全景](https://www.cugb.edu.cn/pano/qjxy/b/)的操场1 10100534（素材 69066372 f/r）由一端看台侧向望另一端，操场2 10100535（69066373 r/b）在中部看对称分区、看台下浅色墙及梯，操场3 10100536（69066374 r/b/l）在相反端观察。两端同时看到蓝座紧邻黄区，中心红区明确，支持方向与颜色顺序，不主张每块分界、级数与构件长度已现场测量。
- 范围：保留足迹八顶点和标识，旧 15.2 米泛化楼体估高在档案中保留，现约 11.3 米为陈列估设（底沿至棚顶），楼体替换为接地浅色基座、12级估设座阶、可编辑翻边座、阶梯护栏、浅色棚面和背承斜杆。未确认的背面、座位数、跨度、台下逐樘位置均不作测绘承诺。12级、折线/拱棚模数、护栏及台基标高为可调整风格近似，不构成工程或结构验证。座椅按颜色合批为 Blender 可编辑网格，可在编辑模式选取单个坐垫。未改球场、跑道或相邻楼体；不嵌入原图。
- 总装调用 `apply_grandstand(scene,parent,data)`；`VIEWS["west-field-stand"]`；重开 `check_grandstand(scene,data)`。依赖原工程 `build_blender.py`、`build_east_gate.py`、`refine_teaching_1.py`。独立命令：`blender -b base.blend --python-exit-code 7 --python refine_grandstand.py -- --lod PROJECT/lod --layers PROJECT/lod/conference-east/scope-layers.json.gz --out b095.blend --views west-field-stand`。

北端靠运动场入口的[外梯双跑与连接平台](GRANDSTAND-NORTH-STAIR.md)已另列取证和模型范围。

## 棚面分跨复核（2026-12-23）

校方[2023 春季田径运动会全幅正面](https://www.cugb.edu.cn/u/cms/www/202304/21203608nt0w.jpg)（[报道](https://www.cugb.edu.cn/xynews/43846.jhtml)，6000×4000，SHA256 `d4ef8e87a0afce12d540cf009d49fe8aae7dbe1dcfb953939edc396487943eb8`）可同时辨两端：从一端向另一端为 7 宽、1 过渡窄、3 宽、3 中心窄、3 宽、1 过渡窄、7 宽，共 25 幅。2026 秋季[同向近景](https://www.cugb.edu.cn/u/cms/www/202611/01143452m4f7.jpg)（6752×4504，SHA256 `d3d706913505fb3d1d35c89400351a02bc82df4ba2f52883a8db5d9b4be04e6d`）两端截断，但 3 中心窄与两侧过渡窄幅的相对顺序一致。旧17幅模板改为25幅，每边由宽7+过渡1+宽3组成；过渡/中心宽度分别取宽幅约0.65/0.50、宽度依旧原总长和轮廓归一，非实测毫米数。维持原棚的进深、最高点与整体足迹；重建对应格构及后承支撑的分幅，不改座席、外梯、墙体、地面、道路及其他楼栋。重开验收逐膜片数及尺寸、相邻接缝、各幅中央垂直射线和既有北端外梯/端墙；不宣称是结构深化设计。
