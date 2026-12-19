# 地大南路：南界新段道路边线诊断

对象：OSM `w29812789`，约 X395–440 的地大南路南界短段，不是先前修改的成府路。首都之窗[公开道路名称](https://www.beijing.gov.cn/ywdt/gzdt/202102/t20210205_2277378.html)列地大南路（奥运大厦北路）；北京交管[交叉点名录第 130 项](https://jtgl.beijing.gov.cn/jgj/jgxx/gsgg/559365/326041986/index.html)支持它与学院路西辅路相接，不作为宽度证据。

以原生 z19 同一瓦片，按项目原点 E443707.894406 / N4426706.448431（UTM 50N）检视 [12718](https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/12718/19/198508/431584)、[49999](https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/49999/19/198508/431584) 和 [34007](https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/34007/19/198508/431584)。服务版本不是拍摄时间。前两版北侧可指同一类浅铺／沥青交界，34007 树冠覆盖，不用于补全；交界不一定是真实路缘。

| 原瓦片 U 列 | 100 | 112 | 124 | 136 | 148 |
|---|---:|---:|---:|---:|---:|
| 12718 北侧浅／深交界 V 行 | 1 | 1 | 1 | 0 | 0 |
| 49999 北侧浅／深交界 V 行 | 4 | 4 | 4 | 3 | 3 |

只覆盖约 X412.56–423.56 的短段；换算到本地 Y 约 −115.82 至 −116.71 m，两版相对偏约 0.685 m。南边被入口前场、阴影和树挡住。不能把靠南的浅人行铺面或沥青白线当实际机动车道边；模型 X395–440 横截面的约 5.503 m 是原有 5.5 m 套板的斜剖宽，不是实测。**本批道路网格不改。** 将来只在取得可配准且看清两边的资料时更新该段，不再重复解读这组影像。

三瓦片 SHA-256（按上述顺序）：`82c0677926b4a380d558f4769e908a67e10edd8bc08c77efd9f1736e2029ed17`、`bb95856bab98e3eea561cb155ea3dbf04b20d30a7ebe11b6cf3b4a9e5a21cb8b`、`ebb85daf6f22c6b62928b8e705701a4d74bc784fd76b67fb8262b317119e7bd8`。
