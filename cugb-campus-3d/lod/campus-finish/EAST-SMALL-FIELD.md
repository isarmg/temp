# 东操场西侧小足球场 w992619539

## 证据
当前 Esri [World Imagery 19/198505/431582](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/19/198505/431582) 与 Wayback [34007](https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/34007/19/198505/431582)、[41468](https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/41468/19/198505/431582)、[12718](https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/12718/19/198505/431582) 的同位置原生256px瓦片均明确可辨篮球场南侧、四绿排球场北侧、大足球场西侧的小绿场。两端是圆弧接短平线、中心完整圆和中线；当前/12718可见两端浅白小框，较早影像对应相同场地。Wayback发布版本不等于实际拍摄时刻。

校方[教师手册](https://jgb.cugb.edu.cn/u/cms/jgb/202410/30113131wfpl.pdf#page=242) 列五人制足球场为足球协会活动地点；[校方体育场介绍](https://www.cugb.edu.cn/xyfg2/39104.jhtml) [航视原图](https://www.cugb.edu.cn/u/cms/www/202008/18091715umdw.png) 旁证运动区绿面、白框和毗邻篮球场，但不能由远景判定此小场每一细节。本次不将该场声明为具备认证赛事尺寸；没有地面独立近摄，不仿造未证网片或围栏。

原scope有独立 w992619539 sport=soccer，原模型 `field_marks` 给所有soccer生成矩形禁区和泛用24段中圆；这与影像圆弧实情不符。沿原地块世界坐标边界、原有绿色场面及标高保持，保留旧抽象线网格数据，关闭其显示，以真实可编辑白边、中线、圆形中圈及两端圆弧带短直段替换。白框只做照片/遥感明确外形（两柱、上梁、浅底脚），不加网片或运动安全细节。

白线矩形约24.10×41.60 m，中心(290.35,22.70)，方向0.026 rad，线宽约0.115m，弧半径约6.25m；均为图像与原轮廓视觉估配，不是现场测量。新组件17独立可编辑网格，未修改周围北篮球、西侧排球、大足球场、道路、树木与争议围网。接口 `apply_east_small_field(scene,parent,data)` 与 `check_east_small_field(scene,data)`。

Blender4.3.2 最小实际几何场景以原scope逐点复制的真实 w992619539 边界与原 source_perimeter 算法一次运行 exit0：17网格、1002.56m²标线区、双弧线、双白框、1087位置点与7原地面实体探针通过。环境重启后不再重开整校；完整项目由根统一装配。