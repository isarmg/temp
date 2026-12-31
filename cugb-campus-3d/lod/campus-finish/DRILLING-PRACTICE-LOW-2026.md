# 测试楼与教10之间 · 现代钻探实践中心红坡低房

该处是正式模型缺漏的独立低矮外部建筑形态，不是新增档案编号，不重新启用被用户排除的建筑。范围以当前正射、现有道路和旧教10院陈列为边界，仅建两片明确可辨红屋面近似范围及低墙可见外观。

- 校方全景 [036/b 原图](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820755/imgs/mobile_b.jpg) 2500² 像素的浅米色墙牌可辨「现代钻探实践中心」及英文后半部“Drilling Practice Center”，有低红金属坡面、深灰檐边、浅竖边、灰米砖墙与褐灰勒脚。独立机位 [037/f 原图](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820756/imgs/mobile_f.jpg) 与测试楼东南端037/b为同站相反面，本图展示相邻低房的西面可见窗口、中央红棕门面、阶梯式坡檐和连续低墙。旧全景用于形貌，不假定最新门窗已逐块确认。
- 现行 Esri [z19 原片](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/19/198507/431584) 及相邻6片明确显示两座教学楼之间、教10西院西侧的红顶北窄翼与相接南低翼；[Wayback 49999](https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/49999/19/198507/431584) 和 [34007](https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/34007/19/198507/431584) 见同址南半红顶，其余遮树。不把 Wayback 发布版本当实际采集日期。现行影像 [屋顶点原始元数据](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/identify?f=pjson&geometry=116.34568620645805%2C39.98789302906526&geometryType=esriGeometryPoint&sr=4326&layers=all&tolerance=2&mapExtent=116.34468620645805%2C39.986893029065264%2C116.34668620645806%2C39.98889302906526&imageDisplay=512%2C512%2C96&returnGeometry=false) 确认最高清层 2026-01-11，WV02/Vantor，0.5m，精度8.47m。因此以相邻建筑及斜路相对位置拟合，不作为实测坐标。
- 官方[工程技术学院实验室介绍（2020-11-23）](https://bm.cugb.edu.cn/prospection/c/2020/11/23/645414.shtml) 记载该中心面积约300m²；[2026-01-18学校仪器系统明列该中心位置](https://dxyq.cugb.edu.cn/genee/equipment/1228)，证明机构仍在用。这里不从仪器或室内档案推断内部空间、使用功能或结构参数。
- 根据模型原点 E443707.894406 N4426706.448431 投影现行 z19 拼片，保守拟合北翼 x426.8–434.2/y−95.0..−81.2，南翼 x428.7–442.25/y−108.8..−95.0；合屋面投影约289.11m²，名义最高3.87m（以单层低屋和旧全景门窗比例估配）。西侧既有斜路 w437731458 保留，东侧教10院旧陈列网格最西边 x442.969，拟合屋面与之仍有至少0.719m横向净距。真实基线该范围无已建现代钻探本体；source/layers 中附近 B025/教11最东 x400.822、B033/教10最西 x451.08。owner-scope-exclusions 中11座 B编号均在校区西/中西；最近排除街区建筑边界 y≤−127.147，低屋拟合最南−108.8。没有恢复任何已排除实体。
- 只建闭合红四坡屋面两片、两块低实体体量、灰米西墙、褐灰低脚、淡灰竖边、两翼各两个可辨暗窗及一个红棕门外观（位置、尺度及分格采用图像估配，不称实测）。遮挡与未核墙保持简化，不猜屋内、门牌字体、设备、塔架、树、车或新增围栏；不修改任何原生对象。

实读原始字节 SHA256：

- 036/b `f1640a8ab54265e950a52df2a8e0b952d6ee68aac3f6baea5937eda5922e73e6`
- 037/f `bdbe8ced53ad6175206411977f7e6d567e65a4d193e7d07a4859b1a665e8c5dd`
- 现行431584 `6476b8ff3ecef28f00b2db200085e52454f860c4340adcc77ba022ccdbcc8465`
- 49999/431584 `08ae62445d1c97ec501485bc39129937a24c9f805c14417e53492d60e7b45ae8`
- 34007/431584 `50dca5e5912787636d4eddc7d5208e4eb19a6a58ec0972546d18b49753ee3e4f`
- 精确点元数据JSON `2229c7e3fca0277850633ecee3cae58bba1a977b141fe3f86854938751e167b9`

接口 `from refine_drilling_practice_low import apply as apply_drilling_practice_low, check as check_drilling_practice_low`；在最终室外场景全部旧组件建好之后调用 apply(scene)，读回复核 check(exterior)。两块拟合屋顶各13×21探针、每块四个范围外探针、两翼9×14地面探针，闭合Mesh、旧教10陈列横向净距和最高点读回均为模型检验，不能代替现场结构验收。

独立实际已发布 f639a0fa 完整场景（Blender 4.3.2）应用阶段返回：36个新可编辑网格；2座四坡檐、546屋面实际射线、8范围外检查、252原地面探针通过；旧陈列横向净距0.72m。名义投影289.11m²、高度3.87m；应用前22场景、10803室外对象。由根最终统一保存并重开验证全部候选。
