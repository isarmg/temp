# 东操场北侧篮球铺面 w171762250

## 实景与范围
- 当前 Esri World Imagery 19级 [198504/431582](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/19/198504/431582)、[198504/431583](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/19/198504/431583)、[198505/431582](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/19/198505/431582)、[198505/431583](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/19/198505/431583) 拼片可清楚辨认原地块两排、每排五块绿底球场，砖红间区和每场红中圆/罚球矩形、浅色端线中线弧线，以及多排篮架。原始256像素瓦片只用判读，不作材质，不将影像发布版本当准确拍摄日期。
- [校方2021年地信学院东操场篮球争霸赛](https://sgit.cugb.edu.cn/c/2021-04-06/666258.shtml) 的[原图97322](https://sgit.cugb.edu.cn/upload/resources/image/2021/04/06/97322_700x700.jpg) 与 [97324](https://sgit.cugb.edu.cn/upload/resources/image/2021/04/06/97324_700x700.png) 显示西看台背景、绿色比赛面、砖红中圆和罚球区、白线、独立蓝色前伸篮架、透光矩形篮板与暖橙圈、浅色网。地面照片旁证外观而不是十场位置的逐个现状核查。
- 校方[田径运动场介绍](https://www.cugb.edu.cn/xyfg2/39104.jhtml) 说东运动场有9个标准篮球场，本次忠实按当前影像重建**十块可辨绘线地面**而非将其声称为十个符合赛事标准的球场。现有 scope 的 w171762250 标签明确 sport=basketball；本区域不是已重建的东场西侧四绿场 w992619540，也不是南网球区。

## 可编辑几何
沿现有 w171762250 原世界坐标边界做约束三角剖分，砖红区和十个14.55×27.4m的绿面是同一精确覆盖原地块的无重叠网格；坐标按像素估配，转角约0.028rad。十块地面分别具有独立红中圆/罚球区和白边线/中线/弧线。20组篮架分别建静态蓝杆与前伸梁、斜杆外形、透明篮板及细框、橙圈和灰白网，不模拟器材的功能或机械安全。篮架尺寸是视觉估配。旧场地对象和旧抽象标线数据保持，仅关闭旧求值显隐；不改场地边界、道路、围网、周围建筑或其他运动场。

Blender4.3.2 最小实际几何场景以真实 scope 原地块轮廓、原 refine_east_courts 的 source_perimeter/area 算法及此源生成运行exit0：10块绿面、10红区网格、10线网格、20组静态篮架、绿面3986.7m²、50实地面探针成功。完整项目由根统一装配。接口 apply_east_north_basketball(scene,parent,data)，check_east_north_basketball(scene,data)。
