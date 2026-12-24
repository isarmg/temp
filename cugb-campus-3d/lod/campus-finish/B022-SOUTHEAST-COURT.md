# 教工餐厅 B022 东南广场：灰石铺面与树池
本次只校对地面和可见附属构件，不重做已验收的B022南出口、东入口、两草坪、坡板及[东侧自助图书馆](STAFF-LIBRARY.md)，也不修改B027、学14、学17建筑或上次学9/学15西侧道路。

## 独立机位与航影
[校方北地全景](https://www.cugb.edu.cn/pano/qjxy/b/)原始索引 north：094=59.43°，097=-116.12°。094 的教工餐厅热点 ath=-30.666°，相减为269.90°（向西看东面入口）；097 热点 ath=-118.586°，相减为357.53°（向北看南出口）。094→096导航182.45°，097→096导航78.46°，连接096位于教工餐厅东南一侧，朝西/南的片组也能看到连续浅灰石板。不是同一机位的旋转图冒充独立角度。校方全景索引登记年份、航影版本号均不解释为准确拍摄日。
- [094/f](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820813/imgs/mobile_f.jpg)、[094/b](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820813/imgs/mobile_b.jpg)、[094/l](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820813/imgs/mobile_l.jpg)、[094/r](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820813/imgs/mobile_r.jpg)：石板连续接旧东入口夹道、两草坪窄缘、藏在树影附近的深灰嵌条及圆形地面检修盖。
- [097/l](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820816/imgs/mobile_l.jpg)、[097/b](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820816/imgs/mobile_b.jpg)、[097/f](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820816/imgs/mobile_f.jpg)、[097/r](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820816/imgs/mobile_r.jpg)：出口两阶短坡、浅灰矩形石板、短深灰长条、可见方盖、南向两棵白涂树基与方形栅孔。没有根据停放车辆推断车道性质。
- [096/f](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820815/imgs/mobile_f.jpg)、[096/b](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820815/imgs/mobile_b.jpg)、[096/l](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820815/imgs/mobile_l.jpg)、[096/r](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820815/imgs/mobile_r.jpg)：东南转角两路相连且石板多条灰深色带，边缘有花床和树池；花床几何不在本次范围，未知背后绿域不延伸建模。

原始图均实际读取，SHA256见[来源清单](b022-court-evidence.tsv)。Esri Wayback 34007（[示例](https://wayback.maptiles.arcgis.com/arcgis/rest/services/world_imagery/wmts/1.0.0/default028mm/mapserver/tile/34007/19/198501/431577)）、41468、49999；每版四张，共12张，z19，x431577–431578、y198501–198502。按EPSG:3857瓦片网格拼合再投影 EPSG:32650，原点 E443707.894406/N4426706.448431；原生像素约0.229m，0.1m重采样仅用于显示定位。三个版本显示南侧浅石硬地约x10–24/y235–245、转角宽处x32–46/y246–254、东入口路带约x36–45/y255–272，树冠遮蔽的部分结合地面视图估配，不能认定为测绘。没有把整处阴影下的园地填平。在y230.5–271.6内限定约606.16平方米模型包络（含原有接道覆盖范围与树孔，非测绘道路面积），西端只做到教工餐厅前局部。保留原道路对象、入口石道、南接道和侧翼铺地真实名义高度。新面最高 .063m 不盖原 .066m 门前接道、.09m东入口石道、.146m草坪；南北两端均在1m内贴合原路 .0522m。东门草坪端缘原六个端点及石道外缘坐标实际读回（南端36.37520m→北端35.65213m），新石板路西边依斜缘收进旧边，旧草坪/石道仍为原对象，19×3×3=171个原边外整景射线确认无旧沥青夹缝。

## 几何
- 4种灰色闭合独立石板批次；0.62×0.31m错缝网格为名义视觉尺寸，不作实际石板规格申称。3mm真缝和闭合基层实际分层，深嵌条用实体石板而非贴图，四组范围仅按照片可辨的局部短条估配，不外推全部装饰线。
- 两个约1.36m见方树池留真实开孔，单独金属框和实际条间可见缝；名义树干及树冠根据实景两棵树的相对位置与航影冠影估配，不宣称树种/精确株位或冠幅。树底白色实体层，树枝、分材质真实折叶网格。方形与圆形盖各一个，铺地真实留孔、圆形盖与周边补石成几何连接；盖子具体地下用途和工程承载未知。
- 严格保护旧门口路径、坡板、草坪、已交付自助库和上一轮学9／学15道路。未添加停车车辆及临时物、未把源照片保存进模型。
- 14个可编辑新增网格，11个闭合网格、3个折叶网格，4333个裁切实体板件、26000个板面和1003个局部/整景实几何验收探针通过（包括旧门口、草坪、侧翼接道的六个控制点及171个接缝探针）。实际候选在3abbfcc正式模型上另存、重新打开；正式成功以CI下载后的核对为准。实际前后图使用同样相机，不是参考图生成。
