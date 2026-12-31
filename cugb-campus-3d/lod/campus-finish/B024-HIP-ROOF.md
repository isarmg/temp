# 学9楼 B024：连续四坡红屋面及北坡三处凸起

新查两期 Esri Wayback 图像，在校园源数据 EPSG:32650（E443707.894406 / N4426706.448431）转投 EPSG:3857 并叠加 B024 原足迹 (50.608,144.977) → (111.239,146.705) → (111.681,131.362) → (51.050,129.634)。北侧 U 形学15楼、东侧南北道路两处斑马线、西侧通道、南侧绿化及横向主路共同锁定 B024，西面相邻的学10红屋顶不混入本楼。校方[学9楼维修记录](https://xyjs.cugb.edu.cn/c/2022-10-12/762766.shtml)与[网上迎新](https://yingxin.cugb.edu.cn/cugbyx/building_x9.shtml)辅助确认本楼身份，原南面四层、灰梁柱和平檐的证据和几何保留。

## 实际采集日期与图像

在学9屋顶中央点 EPSG:3857 (12951085.527444024,4864475.7730128355) 请求两期 World Imagery Metadata identify，均实际返回 30cm resolution metadata：
- [2025_r07 元数据查询](https://metadata.maptiles.arcgis.com/arcgis/rest/services/World_Imagery_Metadata_2025_r07/MapServer/identify?f=json&geometry=12951085.527444024%2C4864475.7730128355&geometryType=esriGeometryPoint&sr=3857&mapExtent=12951005.527444024%2C4864395.7730128355%2C12951165.527444024%2C4864555.7730128355&imageDisplay=1024%2C1024%2C96&tolerance=1&layers=all&returnGeometry=false) SRC_DATE=20250423、LG02 0.34m、SAMP_RES=0.30m、SRC_ACC=8.47m；影像版本49999。
- [2026_r12 元数据查询](https://metadata.maptiles.arcgis.com/arcgis/rest/services/World_Imagery_Metadata_2026_r12/MapServer/identify?f=json&geometry=12951085.527444024%2C4864475.7730128355&geometryType=esriGeometryPoint&sr=3857&mapExtent=12951005.527444024%2C4864395.7730128355%2C12951165.527444024%2C4864555.7730128355&imageDisplay=1024%2C1024%2C96&tolerance=1&layers=all&returnGeometry=false) SRC_DATE=20260111、WV02 0.50m、SAMP_RES=0.30m、SRC_ACC=8.47m；影像版本12718。其属性记录 ReleaseName 2026.R06，不把影像服务版本或发布日期冒充真实采集日。

两期均可直接看见红色长屋顶的中央长脊与左右斜收、北坡三处同位置浅红/浅色低凸起。影像的视角偏移以形态及相对位置判断，不平移档案底层建筑。凸起不能辨明用途，不假定是烟囱、风机或天窗。原航片不入仓，实际下载定位关键瓦片 SHA256 如下：

|版本|原始瓦片 z/x/y|SHA256|
|---|---|---|
|49999|[19/431578/198503](https://wayback.maptiles.arcgis.com/arcgis/rest/services/world_imagery/wmts/1.0.0/default028mm/mapserver/tile/49999/19/198503/431578)|ee46e83be9a4142e6a9ac2bb846073aa0f83863e445415da37ec0790859ef236|
|49999|[19/431579/198503](https://wayback.maptiles.arcgis.com/arcgis/rest/services/world_imagery/wmts/1.0.0/default028mm/mapserver/tile/49999/19/198503/431579)|24e8f5841fe48587928fe6889344e8b945d60077b12ac37544b834e24f47c156|
|12718|[19/431578/198503](https://wayback.maptiles.arcgis.com/arcgis/rest/services/world_imagery/wmts/1.0.0/default028mm/mapserver/tile/12718/19/198503/431578)|7512d6a60400d8e72982574b892c51755d879831c320e51a6c3cf6d9508d2955|
|12718|[19/431579/198503](https://wayback.maptiles.arcgis.com/arcgis/rest/services/world_imagery/wmts/1.0.0/default028mm/mapserver/tile/12718/19/198503/431579)|62839bf7cdef6af89889387ec3ab712f2573ddcc659a8fcab5d65c4175eee36e|

## 新几何和验证

原 B024 平壳顶 13.12m，不更改墙体、既有灰色檐板、屋根、窗或道路。60.656×15.349m 原足迹上方做一整件四坡闭合网格，名义挑檐0.35m、升高2.60m、名义脊15.78m，低饱和暖红色。北坡三件独立闭合凸起仅作外形，按影像各距西头约10.1/29.9/52.7m，斜底与实际屋坡接触，均保留原楼父对象。坡高、挑檐和凸起尺寸是估配，不是现场测绘，也不宣称已核北立面。

在 Blender4.3.2 使用正式 release 9552b36dbef8 已校验的原始模型，实际选择性附入 43 个 B024 命名对象（含屋顶编号字对象及原楼根），新建4件独立可编辑网格，原附入网格全部顶点世界坐标不变。4个实体通过闭合流形与正体积检查、465条屋面基准垂向射线、4条屋外无物探针、27个凸起与实际斜坡接触／顶面双向位置探针，保存并重开 .blend 同样通过。合成原足迹壳也独立通过。正式整校园发布仍由集成总装执行。

接入：`refine_dorm9_hip_roof.apply(scene)` 在学9已有细节完成后；`check(scene)` 返回实际统计。旧 `check_dorm9_west.py` 保留原四个屋顶基准探针的命中 B024 根和 13.12m 原断言，先要求命中新屋面，再仅临时隐藏新增屋顶集合重跑原探针，恢复可见性。其他旧南立面、入口、台阶、空白墙和地面检查未改。
