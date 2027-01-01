# 摇篮路北支 w437731460：三时相证实的西侧连续铺面（100.8㎡）

教3/教4之间摇篮路北支 w437731460 从 x≈404.4 / y≈128.6 向北接 w437731461。原 OSM 没有实测宽，源生成器 `width=5`，原路是真实保存的独立平片，顶标高+0.05136m。此轮纠正实际原路西侧留成裸底地表的情况，不改原路中心线和存档宽度，不更改摇篮路主路和东门斜路任何对象、不新建车位、车辆、停车标线、树和围栏、不改东侧遮挡边缘。

## 地面及原生影像

- 校方2023全景[017/l](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820736/imgs/mobile_l.jpg) 原生2500² SHA `896c81774e4b468af6988ead090cc9d6eed990e83e65c94dccc482e27427dc9e`，可见连续石砖人行带、树脚、浅低缘及路面/停车邻域；[018/l](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820737/imgs/mobile_l.jpg) SHA `2b7d235d1011a560b44d60f1e83aa51265502b15619fc2d52e17479dfb9d87cb` 为不同站、从摇篮路交会处查看连续开敞北支路面。019/b、r 与教学楼路侧对应旧地表仅作相对参考。不是精确车道测绘；不凭车辆临时布置判断车位数量，也不复制照片。
- 核心原图 z19/y198503/x431584，按源UTM32650 E443707.894406,N4426706.448431投影，分段检查三大相交路口和旧底图相对关系。原5m西缘约X401.52（Y137）到X400.17（Y167）。34007及41468在旧西缘外西侧连续约4–5m可辨硬路灰面与浅缘，当前少叶图可辨车邻相同铺装域。源投影绝对精度不等于相对铺面宽度，不把某期阴影当东界或树移除。新增仅采用明确域内部保守3.2m，不声称实际全断面总宽。

|原图|SHA256|
|---|---|
|[current](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/19/198503/431584)|`f4bf473ef72d1ebcfdcf319f39a91b18e0ed710762b8606e53ef42d76905a05f`|
|[34007](https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/34007/19/198503/431584)|`de303b6f896e44bc661b344eecc513a0ccf8275ecf3ba72b199ea2551b511ff6`|
|[41468](https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/41468/19/198503/431584)|`60fb6f8d7c98c43567df38bfe5de903ed57e36bbbc951ec352ecac8aa7c3cfd1`|

[当前中心影像元数据](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/identify?f=pjson&geometry=116.34532590831225%2C39.99005332646337&geometryType=esriGeometryPoint&sr=4326&layers=all&tolerance=2&mapExtent=116.34432590831225%2C39.98905332646337%2C116.34632590831226%2C39.99105332646337&imageDisplay=512%2C512%2C96&returnGeometry=false) 实读 20260111 / WV02 / Vantor / 0.5m / 8.47m。发布版不当采集日期，原生图不入仓。

## 实体和真实入口

实际源路西缘外 −0.02m 为原校园地表。基于原西侧边界求交，新增单一闭合铺面薄体从 Y134.0 到168.10m，南端5.2m渐宽、主体3.2m、新铺面积约100.8㎡，与原北横支接续。表面复用原路“旧干沥青”材质，高程+0.05106m（仅比原路低0.3mm，重叠约65mm避免缝隙与共面闪烁），底至−0.027m接原地表。保留原屋、原树、原路和道路边界几何；**不更改原OSM路宽字段**，新铺面保守表示原路西侧已见铺装域，不作为交通工程实测。原道牙、人行砖真实整体外边缘和东侧树遮带待现场补拍，不在未知区域外推。

`apply_yaolan_north_branch_widen_2027(scene,layers)` 在旧摇篮路及斜路完成后执行；`check_yaolan_north_branch_widen_2027(scene,layers)` 首验原路几何签名、旧接地、真实新面首击、旧路接缝及两侧未侵占。真实根 `twelfth-combined.blend` SHA `8ad71e131ef09da6f9fcfce11e4dd6cadd2a1de2f1dd0aae9f60c8c14f0fb9cc` 选择性append候选。Blender4.3.2实际新实体一个；524点施工前实际裸地/北横支检查、524新表面、45路缝、18之外、15北支接驳实际检查通过。初次66原对象全签名保持；22场景由主装复核。

最终扩充真实小夹具至127原对象，包括旧全部路网及路缘，应用/保存/独立重开均exit0，127原签名保持；旧摇篮路924路面/3696净空/150坡接/46西缘石，在新路面以前及重开后完整通过。两源码用 ast.feature_version=(3,11) 解析通过。
