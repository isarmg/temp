# 东操场南侧网球区：三组球网

基线：`b20b673d1b31ba48f2572135ec8d48c57b7ff8bd`。原分项 [EAST-TENNIS-COURTS.md](EAST-TENNIS-COURTS.md) 已用航空图定位三块独立蓝场，保留旧地块 w658096487。本批只补各场中部垂直于南北向长轴的网球球网，不改原地块、漆线、其他运动场、外围围网或树木。

## 新实景依据

- [外国语学院 2025-11-28 网球赛报道](https://sfl.cugb.edu.cn/xyxw/49994.jhtml)：明确活动日期 2025-11-02、校内网球场。实际取得的[场地全景原图](https://sfl.cugb.edu.cn/u/cms/sfl/202511/28093501k2t7.jpg)显示蓝色地面、周边绿框网及旁侧操场灯杆背景；[活动原图 280936387mtk](https://sfl.cugb.edu.cn/u/cms/sfl/202511/280936387mtk.png)、[2809363894i9](https://sfl.cugb.edu.cn/u/cms/sfl/202511/2809363894i9.png)、[28093639x0y7](https://sfl.cugb.edu.cn/u/cms/sfl/202511/28093639x0y7.png)可辨前景横置浅白边带、下方深色透空网；不复刻照片人物、临时赛事横幅或围挡布。两张与网带相关的实际图片 SHA-256 分别为 `36d34e8ea4f94918aa2940505ead59ffd23b95fe5b0a5632984bc2c5bd042d5c`、`51dc3b7f81cdd92511dedcd1d9544cee291691c4ed719e10d0190341125cffc6`，全景照片 SHA-256 为 `29fd7ee921a1b64612fd688c3fd2c918ae72603b0eaa41f5c3caead05f42b7c4`。
- [当前影像](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/19/198507/431582)与同列北邻片，以及[Wayback 41468同位片](https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/41468/19/198507/431582)交叉核对：三场漆线中部均有独立的横向深线，超过场内左右边线小段，其相对位置与球网吻合。当前冬季影像有树影，在早先图上三条横线更加清晰，不将树影当成网。当前南片 SHA-256 `b6d606bcd703a85deec9ad46760d46d47c3cb45708a828e76afa14435a42c783`，旧南片 `1df7219d10b57381d039051eadfc509e45125f962ba66906344abe82e11589ce`。
- [当前影像元数据识别](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/identify?f=pjson&geometry=116.3441714644432%2C39.98785450301258&geometryType=esriGeometryPoint&sr=4326&layers=all&tolerance=2&mapExtent=116.3431714644432%2C39.98685450301258%2C116.3451714644432%2C39.98885450301258&imageDisplay=512%2C512%2C96&returnGeometry=false)在此场地返回 WV02、`DATE (YYYYMMDD)=20260111`、`RESOLUTION (M)=0.5`、绝对定位精度8.47m；实际影像采集时间是 2026-01-11，不以发布版本号冒充拍摄日期。由于绝对定位误差，网轴复用原已定位场内四角而非独立重新定位。

## 几何

每场仅新增两座暗绿柱、一个透空网格、一条跟随顶边轻垂的白色薄带，共12个独立可编辑网格。柱距取既有双打漆线宽加两侧各约0.92m，横轴位于每场长轴中点。球网端部1.065m、中央约0.92m、柱直径约0.104m等均为外观名义估配，不声称该场实测、竞赛标准认证或器材固定/安全参数。网格开孔用于校园外观，非纺织制造数据。无推测外圈围网位置、设施型号或其他物件。

接口：`apply_east_tennis_nets(scene)` 紧接既有 `apply_east_tennis(scene)`；`check_east_tennis_nets(scene)` 检查三网四部件、柱基位于既有蓝色外围、网格真实开孔和网带；继续执行原305条漆线/场面射线。独立测试脚本重复使用已发布的完整Blender基线，比较新增前后原表面网格与22个场景。
