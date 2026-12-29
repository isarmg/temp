# 东操场主足球草地 w992619538

## 实景
Esri Wayback [41468 19/198505/431582](https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/41468/19/198505/431582)、[198505/431583](https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/41468/19/198505/431583)、[198506/431583](https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/41468/19/198506/431583)、[198507/431583](https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/41468/19/198507/431583) 等拼片清楚可见主场横向深浅相间草带、全部场线、大/小禁区、靠中侧弧。12718同级拼片仍能辨横绿带和北端白球门，南端受大片阴影阻挡，不依据陰影推断新设施。两个发布版本不等同确切拍摄日期。
[校方体育场介绍](https://www.cugb.edu.cn/xyfg2/39104.jhtml) 的[航视原图](https://www.cugb.edu.cn/u/cms/www/202008/18091715umdw.png) 实见相邻北篮球区、东大场北端白框球门及浅色网外形；[2025校工会东场活动](https://xgh.cugb.edu.cn/c/2025-04-21/824278.shtml) 与[2026雪景](https://www.cugb.edu.cn/dgsh/52980.jhtml)旁证场区和草地。现有scope确认为 w992619538 sport=soccer、名称东操场。此批不复做其西邻小足球场、四绿排球地、北篮球区、南网球区、既有三高杆及争议围网。

## 几何
原有东操场网格、数据、可见属性、世界坐标轮廓和标高全部保留。新增可编辑十四横带薄网格以原轮廓精确裁切覆盖（7448.47m²），不是扩大原地块；旧泛型抽象线只关闭渲染和视图显示。新增约63.3×105.6m标线区（6684.48m²）、完整圆形中圈、两端大/小禁区及外弧、中心点和端点；估配相对轮廓、线宽、尺寸和条带数，不能作为实测或赛事标准认证。北南各恢复一组白球门静态外观和照片可见的薄网形态（南端外观沿同型估配），不模拟安全机械构造、不恢复遮挡的周边设施。全部程序几何及材质，无照片贴图。

Blender4.3.2 一次最小场景真实源程序＋原scope地块及原 source_perimeter 算法，exit0：十四带精确覆盖面积7448.47m²、14材料地面射线、12场线/白框控制点、双外弧双球门通过；每个新增非草带几何顶点读回位于原地块。完整校园由根统一装配。入口 apply_east_main_football(scene,parent,data)、check_east_main_football(scene,data)。
