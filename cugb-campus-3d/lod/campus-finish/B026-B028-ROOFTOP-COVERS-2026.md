# 学15楼 B026、学16楼 B028：两期同位屋顶可辨物

前版精修明确保留两个楼的屋顶原状，本轮补齐屋顶而不修改其已核的门窗墙面。以现有 UTM EPSG:32650 原点 E443707.894406 / N4426706.448431 投至 EPSG:3857；两期航片均以北侧学15的 U 形楼体、南侧学9红瓦长屋顶、中北路与大学校园绿带将 B026 单独定位；南侧学16呈 L 形楼体，紧靠中北路西侧并与体育馆隔着绿带，北侧近学9及横路。两个楼都没有误配相邻楼体，也不改变现有建筑位置。不同取景角度会造成高楼顶部的绝对影像偏移，按各自屋檐相对位置估配，不把影像边缘当实测坐标。

## 实际原始时相

分别对学15西侧顶物附近 EPSG:3857 (12951064.189541383,4864514.6658262145)、学16北段顶物附近 (12951113.125023022,4864420.775426382) 逐点查询 30cm Resolution Metadata，均实际返回：
- 2025_r07: SRC_DATE=20250423，LG02，SRC_RES=0.34m，SAMP_RES=0.30m，SRC_ACC=8.47m，ReleaseName=Raster Basemaps 2025.R07；对应 Wayback 49999。
- 2026_r12: SRC_DATE=20260111，WV02，SRC_RES=0.50m，SAMP_RES=0.30m，SRC_ACC=8.47m，ReleaseName=Raster Basemaps 2026.R06；对应 Wayback 12718。

可重现元数据请求：
- [学15 2025](https://metadata.maptiles.arcgis.com/arcgis/rest/services/World_Imagery_Metadata_2025_r07/MapServer/identify?f=json&geometry=12951064.189541383%2C4864514.6658262145&geometryType=esriGeometryPoint&sr=3857&mapExtent=12950984.189541383%2C4864434.6658262145%2C12951144.189541383%2C4864594.6658262145&imageDisplay=1024%2C1024%2C96&tolerance=1&layers=all&returnGeometry=false)
- [学15 2026](https://metadata.maptiles.arcgis.com/arcgis/rest/services/World_Imagery_Metadata_2026_r12/MapServer/identify?f=json&geometry=12951064.189541383%2C4864514.6658262145&geometryType=esriGeometryPoint&sr=3857&mapExtent=12950984.189541383%2C4864434.6658262145%2C12951144.189541383%2C4864594.6658262145&imageDisplay=1024%2C1024%2C96&tolerance=1&layers=all&returnGeometry=false)
- [学16 2025](https://metadata.maptiles.arcgis.com/arcgis/rest/services/World_Imagery_Metadata_2025_r07/MapServer/identify?f=json&geometry=12951113.125023022%2C4864420.775426382&geometryType=esriGeometryPoint&sr=3857&mapExtent=12951033.125023022%2C4864340.775426382%2C12951193.125023022%2C4864500.775426382&imageDisplay=1024%2C1024%2C96&tolerance=1&layers=all&returnGeometry=false)
- [学16 2026](https://metadata.maptiles.arcgis.com/arcgis/rest/services/World_Imagery_Metadata_2026_r12/MapServer/identify?f=json&geometry=12951113.125023022%2C4864420.775426382&geometryType=esriGeometryPoint&sr=3857&mapExtent=12951033.125023022%2C4864340.775426382%2C12951193.125023022%2C4864500.775426382&imageDisplay=1024%2C1024%2C96&tolerance=1&layers=all&returnGeometry=false)

## 新增可编辑几何

- 学15 B026/w346765171：南屋檐上方西侧出现稳定南北纵列五个浅灰白矩形顶物：春季图中各浅顶间有深浅界，冬季图中同一列及个别遮挡下的第五个浅色块仍在。采用距西侧约9.15m的列中心，距南檐约3.15、6.50、9.85、13.20、16.55m，单件名义3.60×2.85m，估设凸出0.48m。避免把相连细小管线、杂散细点和不可辨设备用途建进去。原屋面15.24m保留，不复制新的条纹到其它翼。
- 学16 B028/w361378723：北段两件浅色方顶在不同时相都有清楚阴影，在它们东南邻接区有蓝灰色长矩形阵列，长宽及条带方向一致，2025图上至少四条纵向条带清楚。相对东北角向西13.2及9.0m、向南9.2m估配两件3.20/3.35×3.75m凸起，名义高1.25/1.20m。蓝灰色可辨区域以四个封闭长条构件组成一个可编辑网格，长10.9m、宽1.78m、实际间隙0.17m、估设低凸0.16m。原屋面18.95m保留。用途未确认，不宣称太阳能、设备型号或管线，不添加不明小白点或低位建筑。
- 大小、位置、凸出高度皆按屋顶相对尺度视觉估配，不是测绘或现场检查。学15东外墙及学16南短墙现仍没有足够同位地面信息，不以航片虚构立面。

原始影像不入库。可重取的关键瓦片及实测 SHA256（z=19；链接次序为 y/x）：

| 版本 | 原始瓦片 y/x | SHA256 |
|---|---|---|
|49999|[198502/431578](https://wayback.maptiles.arcgis.com/arcgis/rest/services/world_imagery/wmts/1.0.0/default028mm/mapserver/tile/49999/19/198502/431578)|ef2d592401a0331834fcb030c2657c381d923e9864f0ff106025e79af47ecab1|
|49999|[198502/431579](https://wayback.maptiles.arcgis.com/arcgis/rest/services/world_imagery/wmts/1.0.0/default028mm/mapserver/tile/49999/19/198502/431579)|56093f923604a999bf894e230fd85d9187498f4116e22ab15aeeeb86049f5850|
|49999|[198503/431578](https://wayback.maptiles.arcgis.com/arcgis/rest/services/world_imagery/wmts/1.0.0/default028mm/mapserver/tile/49999/19/198503/431578)|ee46e83be9a4142e6a9ac2bb846073aa0f83863e445415da37ec0790859ef236|
|49999|[198503/431579](https://wayback.maptiles.arcgis.com/arcgis/rest/services/world_imagery/wmts/1.0.0/default028mm/mapserver/tile/49999/19/198503/431579)|24e8f5841fe48587928fe6889344e8b945d60077b12ac37544b834e24f47c156|
|49999|[198504/431578](https://wayback.maptiles.arcgis.com/arcgis/rest/services/world_imagery/wmts/1.0.0/default028mm/mapserver/tile/49999/19/198504/431578)|f98d492cc4d2c1cf27260ef4a1eebf7c246a0c6d84732e6d65afbfbc89f21e68|
|49999|[198504/431579](https://wayback.maptiles.arcgis.com/arcgis/rest/services/world_imagery/wmts/1.0.0/default028mm/mapserver/tile/49999/19/198504/431579)|c0954991866e70c088f68b8ef21e180fe287fac9b1b8fb5765f8a6a618726f09|
|49999|[198505/431578](https://wayback.maptiles.arcgis.com/arcgis/rest/services/world_imagery/wmts/1.0.0/default028mm/mapserver/tile/49999/19/198505/431578)|bed3b16586bc2168111a61e3d30b3a438ac28da7c6b5ce753ea59cf4d10ad946|
|49999|[198505/431579](https://wayback.maptiles.arcgis.com/arcgis/rest/services/world_imagery/wmts/1.0.0/default028mm/mapserver/tile/49999/19/198505/431579)|f9de5e7b0f80358553463f987b61d9d30b804d1d20acecbb6436bbba6e3116a9|
|12718|[198502/431578](https://wayback.maptiles.arcgis.com/arcgis/rest/services/world_imagery/wmts/1.0.0/default028mm/mapserver/tile/12718/19/198502/431578)|01d54d805a85651198c6b22a44490c170e44be20cd17e051e7f3f1e1e35c45cf|
|12718|[198502/431579](https://wayback.maptiles.arcgis.com/arcgis/rest/services/world_imagery/wmts/1.0.0/default028mm/mapserver/tile/12718/19/198502/431579)|18db098468363f5a9d0c9fbaec254dcfe97f5973c5a8ea951fa3407eb2102359|
|12718|[198503/431578](https://wayback.maptiles.arcgis.com/arcgis/rest/services/world_imagery/wmts/1.0.0/default028mm/mapserver/tile/12718/19/198503/431578)|7512d6a60400d8e72982574b892c51755d879831c320e51a6c3cf6d9508d2955|
|12718|[198503/431579](https://wayback.maptiles.arcgis.com/arcgis/rest/services/world_imagery/wmts/1.0.0/default028mm/mapserver/tile/12718/19/198503/431579)|62839bf7cdef6af89889387ec3ab712f2573ddcc659a8fcab5d65c4175eee36e|
|12718|[198504/431578](https://wayback.maptiles.arcgis.com/arcgis/rest/services/world_imagery/wmts/1.0.0/default028mm/mapserver/tile/12718/19/198504/431578)|dae86071284caf2f5be7520c44e6d72b2d0d7a2382114059a452ac75b520046e|
|12718|[198504/431579](https://wayback.maptiles.arcgis.com/arcgis/rest/services/world_imagery/wmts/1.0.0/default028mm/mapserver/tile/12718/19/198504/431579)|9d7a9ecf43248b71de2a3e9679d384a12e8b5ced6ff71892d258d70ad36c54f2|
|12718|[198505/431578](https://wayback.maptiles.arcgis.com/arcgis/rest/services/world_imagery/wmts/1.0.0/default028mm/mapserver/tile/12718/19/198505/431578)|b2f1a910571ad3f386f29496f07d377f774d633d37cde97234f7c851305cce1d|
|12718|[198505/431579](https://wayback.maptiles.arcgis.com/arcgis/rest/services/world_imagery/wmts/1.0.0/default028mm/mapserver/tile/12718/19/198505/431579)|a80ff840dc6ce66d46e27cbe65d428d340076f9d88ed800abb4ac9f0cfd69ad7|

## 接入

`refine_dorm15_16_rooftop_covers.apply(scene)` 在学15/学16原有细节之后执行；保存并重开后 `check(scene)` 验证8个新可编辑网格的闭合流形、正有向体积、每片顶面和底面与原屋壳的实射线接触、蓝灰条间真实空隙；原根身份和实际平顶、高度与全部足迹保留。

真实本地 Blender 4.3.2 直接打开正式 release f639a0fa669c 的完整校园 .blend，apply 后新增8网格、275组三向顶底与原屋面接触测距（825条射线）及21处条间空隙；原本 B026/B028 两栋根及子节点202个旧网格世界坐标/顶点面数量哈希全部不变。真实完整 scene 保存后另启 Blender 重开，重复全部检查仍通过。验证脚本为 `test_dorm15_16_rooftop_covers.py`。未获现场实测尺寸；正式总装 CI 由主分支集成执行。
