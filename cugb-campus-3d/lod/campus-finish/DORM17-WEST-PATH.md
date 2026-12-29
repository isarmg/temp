# 学17楼西路灰石步道与贴墙红砖步带

仅补第三批[学17西草坪](DORM17-WEST-LAWN.md)明确留下的道路与墙脚窄铺面，**不改**草坪、六盏草坪灯及低石缘。正式 owner-scope-exclusions 未排除 B021 或道路 w544569993；教工餐厅东南院止于 y271.6，学17北院另在 x48.5–99，均不重建。

- 校方[095/r](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820814/imgs/mobile_r.jpg)面向北，草坪外侧通道为大块错缝浅灰石板、两侧可见淡黄旧边线，内侧贴楼为暖赭红窄带。[095/b](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820814/imgs/mobile_b.jpg)转向南、近处同时见黄线/石板、低草缘和贴楼暖红砖；二者为同一站正交面，不称两独立机位。两张2500²原件实际取得和目检，SHA-256 分别 `6eb31fe9356ed06bd7107bf9b177b047cc66b6485b985003420bc5fd69c01ffc`、`f66f05d42840760563dcd573e35077fcb6d8c6f5406001437b320e1f1762a44f`。
- [091/r](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820810/imgs/mobile_r.jpg) 和 [091/b](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820810/imgs/mobile_b.jpg) 是另一个站，北院路段可见同类灰石及黄色边线，支持北侧连接背景，不当成西路另一方向的逐米证据。原2500²实取 SHA256 `03a6bd42a89fce93a3694bbf544802b16e7094912e427da1484ac8b6a6c76b8a` 与 `536fb2d8ec1dac120b71e4957380d3cbf70c51d8b19c67126da6b69030505e63`。

采用原 w544569993 实际 GIS 路段西边界插值（在 y280 x36.0177，y315 x35.6813），东边止于既有草坪外缘 x=42.55−0.00671×(y−278.65) 外侧3毫米。Y280–314.85 米，34.85m连续主铺面；约6.4m名义宽，不把照片和地图缓冲值当车道测宽。两侧淡黄线以顶面材质带表达，无额外凸起；末端渐回旧路高。保留原道路对象及轴线、原北院裁切，侧面不延及其他院落。石板砖尺寸0.60×0.34m程序化估设，原照片不入仓。

贴墙暖红砖只作既有草坪东缘与B021西长墙之间的独立约1.05m窄带、Y280.2–314.65，避开两个圆弧收口及西南入口，红砖0.29×0.14m估配。道路上可见圆盖，但其精确位置未校准，不把它任意画入或复刻临时车辆、围挡。旧边线是否2026仍保持未证。

新2个封闭网格，Blender4.3.2用真实 scope-layers w544569993 实体范围及已发布 `dorm17_west_lawn` 模块轻量调用通过；主道5、红带5、旧草坪5处探针通过。未开整校等待统一装配。

集成：`from dorm17_west_path import apply as apply_dorm17_west_path`，必须在 `apply_dorm17_west_lawn(scene)` 后调用 `apply_dorm17_west_path(scene,data)`。回读 `from dorm17_west_path import check as check_dorm17_west_path`；`readback["dorm17_west_path"]=check_dorm17_west_path(exterior,layers)`。
