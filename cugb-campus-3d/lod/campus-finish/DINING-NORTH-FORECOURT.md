# B036 餐饮中心北门西侧临楼铺装补充

官方校园全景 100（6664818）正面和右面、101（6664817）背面与正面展示了餐饮中心北门台阶西侧、靠建筑立面的连续浅灰石铺面，以及垂直于建筑立面方向的短条深灰色石材嵌条。全景入口：https://www.cugb.edu.cn/pano/qjxy/b/ 。正面/背面原始图 URL：
- https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820819/imgs/mobile_f.jpg
- https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820820/imgs/mobile_b.jpg

正式场景底模中，x=-88/-84/-80/-76/-72、y=223~231 等点原为校园通用地表（z=-0.02m），与原北门接坡之间存在大片未铺装区域。新增独立闭合基层和实体石板面，保留原餐饮楼、北门台阶、接坡与道路。照片显示深灰石材同面嵌入，而非高起的路缘。采用现有石面上的世界座标程序材质，无额外碰撞、不改变原地面高度。

西界 x=-94、嵌条位置、长度约5m、宽约0.32m均为实景估计而非测量值；位置以已有北门台阶端点与原接坡模型作局部参照。暂时性自行车、红绳排队栏不建模。

集成：`refine_dining_north_forecourt.apply(scene)` 在 existing `apply_dining_north_access(scene)` 之后；`check(scene)` 用于独立基础读回。
