# 东操场南侧网球区：三块蓝场

[学校田径运动场介绍](https://www.cugb.edu.cn/xyfg2/39104.jhtml)将网球区计作一处设施，不代表区内只有一片场地。正式旧模型在其原边界内画了一套通用外框和中线。卫星影像可辨三块南北向场地东西并列、深蓝内场和浅蓝外围，以及三套不同于通用外框的浅色球场线。

## 影像与尺度

- [Esri 41468](https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/41468/19/198507/431582)可辨三块外线、平行边线、两道发球线与中间分隔线；[34007](https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/34007/19/198507/431582)、[49999](https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/49999/19/198507/431582)与[12718](https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/12718/19/198507/431582)交叉核对三片排列，不把树影、灯杆影线与遮挡处计成场地边线。四张原生 JPEG 哈希互异，无法仅由版本号推断拍摄日期。41468 中部代表片 SHA-256 `1df7219d10b57381d039051eadfc509e45125f962ba66906344abe82e11589ce`。
- 以 431582 列、198506 行为合片左上，三场平面四角由西向东分别为约 (34,359)/(80,358)/(85,463)/(38,464)、(101,356)/(145,355)/(150,459)/(105,460)、(166,353)/(210,352)/(215,456)/(171,457)，各组按西北、东北、东南、西南排序。由 EPSG:3857 转 UTM50N 后减 E443707.894406 / N4426706.448431 原点。漆线位置取图上比例，约 8 cm 的画线宽是表现值，不是现场测量，不认定标准竞赛规格。
- 只重做原场边界内表面和线，保留原始标高与边界。球网、支柱及外围围网均未新增；北邻四绿场和其它场地不动。

## 验证

新网格把外围、场内与标线铺在同一平面，分区不叠面；原场面与通用线可逆隐藏。整场从零构建和 Blender 重开均运行面积、三场分区、305 条垂直射线检查，另继续验北邻四绿场。
