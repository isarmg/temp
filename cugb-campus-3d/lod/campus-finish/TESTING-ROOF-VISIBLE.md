# B025 测试楼（教11楼）L形屋面上的可辨浅色管形

此区原屋面为单一低细节几何。新复核当前Esri原生z19瓦片，同楼南翼（东西长边）和东翼（南北长边）可见多条浅色条形实体，与校园建设处[2016年测试楼通风改造竣工档案](https://xyjs.cugb.edu.cn/c/2016-12-23/654576.shtml)描述的东、南侧改造一致。学校[2022科技发展报告第3页](https://bm.cugb.edu.cn/kjc/upload/resources/file/2024/03/27/242009.pdf#page=3)的教5南翼背后航空近景可见浅色外露管形；但后方高楼的具体身份和屋面箱体边界不完全清楚，不用于推断其楼面和设备数量。

影像为 [现行19/198507/431583](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/19/198507/431583)、[现行19/198507/431584](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/19/198507/431584) 及同列上行198506；[Wayback 49999](https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/49999/19/198507/431584)、34007对照仍见相似分布。基于以431583列、198506行拼片左上为原点的原生512×512图，现行可辨浅色轮廓位于南翼约x15–248、y441–477，东翼约x279–299、y331–430。固定B025原脚印 `w338591561` 对齐估配：模型横坐标约330.30+0.232px，纵坐标−64.807−0.206*(py−286)。不同影像屋面投影有位移，坐标取现行影像相对屋面轮廓并保留安全内缩，非工程测量。

此批复原南翼15处、东翼6处明显浅色横条/纵条/L形外露体量，白色管形轮廓宽0.33–0.48m、突起0.42m为近景及影像视觉拟合，不代表设备安装参数。每个条形/L形以一个不重叠转角的实体Mesh独立编辑。不建当前模糊的设备本体，不认定连接关系，不外推遮挡区域，也不猜楼顶箱体高度。原屋面、地理轮廓、楼体立面原样保留。接入 `apply_testing_roof_visible(scene,data)` 在既有测试楼立面模块之后，`check_testing_roof_visible(scene,data)` 验证所有新增实体脚印由原B025屋面承托。
