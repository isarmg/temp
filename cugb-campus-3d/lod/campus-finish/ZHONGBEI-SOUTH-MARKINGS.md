# 中北路南口｜过街线以南一段导向标线

校方 [085 / 6664833 左面](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820804/imgs/mobile_l.jpg) 可辨两条外白线、两条内黄线和临斑马线的白色横封端，另有停车和步行空间。[086 / 6664832 后面](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820805/imgs/mobile_b.jpg) 从独立机位确认同一红楼、公告板及南口位置。只建这组四线及短封端，不复制停车指示、临时小柱、车辆或无法测长的减速带。不从线位或停放车辆推导净车道宽、停车位界或路缘。

[Google 原生 z19](https://mt1.google.com/vt/lyrs=s&x=431579&y=198504&z=19) 与 [Esri Wayback 34007 原生 z19](https://wayback.maptiles.arcgis.com/arcgis/rest/services/world_imagery/wmts/1.0.0/default028mm/mapserver/tile/34007/19/198504/431579) 提供轮廓和轴向锚点。[41468](https://wayback.maptiles.arcgis.com/arcgis/rest/services/world_imagery/wmts/1.0.0/default028mm/mapserver/tile/41468/19/198504/431579) 受树影遮挡，只作拓扑复核。沿用四向斑马线共同配准的南口平移（X−3.74 m、Y−2.39 m）；附带的相对标线间距按俯影像和地面形态拟合，不是现场划线设计。模型 Y89.60–107.55 m 的 **17.95 m** 是更新范围，不是现场全部标线长度。沿用原沥青和过街落坡，没有改变任何道路宽度、树、车位或建筑。

取证原件只在工作区读取。校方两立方面 SHA-256 前缀为 `7c66749dbbe2`、`8221a04e4304`；Google/Esri 对应 y198504 瓦片摘要前缀 `105184e94e77`、`6b884e5824bc`、`f47a0e1d3cdf`。

## 复验

五张可编辑网格单独从既有路面提取支撑标高，在落坡接头按原表面断开；独立重开后检查双白双黄、横封端、各线无错叠、原路面留白及范围外对照，共 563 探针。原四向斑马线检查另行运行，不以新标线替代旧路面检验。

```sh
blender -b PATH/cugb-campus-integrated.blend -t 4 --python-exit-code 5 \
  -P refine_zhongbei_south_markings.py -- verify
```

路口东北角四格[宣传栏及浅棚](YAOLAN-NOTICE-SHELTER.md)是单独的相邻构件，不改变本页的路面及标线。
