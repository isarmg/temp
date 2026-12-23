# 教1—教2东侧匿名小屋 B102：足迹已见、立面及高度未核

此轮只核 B102（w1046074498），不将它或同组建筑改为停车场。原始局部四角为 (457.871,259.314)、(466.009,259.543)、(466.252,250.716)、(458.122,250.487)m，面积约71.86m²。[OSM 历史](https://api.openstreetmap.org/api/0.6/way/1046074498/history)实读仅有 2022-03-29 的 `building=bungalow`，没有楼名、高度、楼层或屋面造型字段；SHA256 `30073b9549a8111fd0fbf40737e0d6cad8ab23e10d08463a2592d62bc9452df3`。不把标签单独 解释为测量结果。

## 原生影像

将原始 UTM 四角转为 WGS84，再用 Web Mercator z19 配准；B102 在 row198501/col431585 的像素范围约 x30.3–67.2、y145.5–185.4（256² 原图）。四个版本各实读两块（431584、431585），另核当前影像核心瓦片。四版本 B102 区域均可看到与邻侧 B100 长屋、北侧 B097 小屋以及南侧 B096 之间分开的浅灰色近矩形屋面，非一片连续车位；当前少叶影像尤其清楚。北缘深带、局部枝影或小斑块并不能识别精确屋檐、屋脊或施工材料。保留原约8.4×9.1米足迹；不声称影像能给出实测檐高、材质或室内用途。12718 与当前核心瓦片字节相同；版本发布日不等于拍摄日。其他三版本视觉及摘要不同。

| 核心原生图 | SHA256 |
|---|---|
|[34007](https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/34007/19/198501/431585)|`20b1a8a13f7fac431a5dad6c31b3d429f5a5566728cd259261bcdf923a8f08d2`|
|[41468](https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/41468/19/198501/431585)|`114192ecf1d5dc7bc3aa67fd51748ba45bea3087066eeffb4554d024a8ee4f97`|
|[49999](https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/49999/19/198501/431585)|`c8ab8afe93688f12ce45eb410971911e1a85ffe3a64b14f35b63b272711ad6a5`|
|[12718](https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/12718/19/198501/431585) / [current](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/19/198501/431585)|`d3ad8f7797f6ccb680a4308f48f839671bdcdab8d8b997d1330bfa71fa1886d1`|

## 地面证据边界与实物复核

[校方全景](https://www.cugb.edu.cn/pano/qjxy/b/)索引已读取，核 016/63820735、068/63820787、069/63820788、070/63820789 共16个原生2500²四面，14面完整解码和目视检查、069/f,r 下载超时截断弃用。[016/f](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820735/imgs/mobile_f.jpg) SHA `66811c238c954d35127c2f59cff0e1bdc8b838187c2722817cbffd6459d82700` 显示灰色围墙和其后较高轻质房，[068/l](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820787/imgs/mobile_l.jpg) SHA `a9583b0cccb34ebdea6e42ff4c5f2df978815c2d76cb935081bafc7e8187a21f`、[070/l](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820789/imgs/mobile_l.jpg) SHA `65aba48a0a0d06450957d1dc2ea1f8231da79fdc90997da0e703ed00e0ae198a` 主要是绿地树冠/教学楼。不能将被挡小屋与灰墙后轻房仅靠近似楼型配准，也不从影像深色像素盲测阴影高度。校方[2026 教2东停车场新闻](https://www.cugb.edu.cn/xynews/52393.jhtml)只支持该局部停车场，与 B102 非同一位置。

Blender 4.3.2 重开主发布7e1bf7c85250真实模型：B102网格8顶点、8面，底世界标高−0.027m、顶+7.54m，房高源字段仍为7.5m用途及占地估算，浅灰顶材质原已有；附属示意门窗16面是几何模板，不是立面实证。因此此次只增加证据记录，不修改高度、立面、屋面、足迹或其他建筑，不把该栋 C 档提升为已完成外观。原始影像仅供判读，不提交第三方图片。
