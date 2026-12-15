# B023 国际会议中心：北塔东北实墙段

仅精修北塔靠东北转角、在实景中无遮挡的中高段。旧稿这里把客房窗的节奏凭感觉延伸到了北面，校方全景可辨为连续的暖灰色石板实墙。其余北向六列、下部、南楼、东面窗格和原西门架，不在此次更改范围；它们不因此获得新实证。

## 证据及取舍

- 学校[全景校园](https://www.cugb.edu.cn/qjxy.jhtml) 102（场景 `6664816`，[r](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820821/imgs/mobile_r.jpg)、[b](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820821/imgs/mobile_b.jpg)、[u](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820821/imgs/mobile_u.jpg)）自东北角辨认东向深进格栅、淡石垂边和转角另一侧的规则板缝。北石墙向深处和接地的部分有遮挡、光照差、透视压缩，不据此抹掉其他区域。
- 学校全景 101（场景 `6664817`，[l](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820820/imgs/mobile_l.jpg)、[u](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820820/imgs/mobile_u.jpg)）用同一东面终止轴与校医院定位东北角，**只校近端翻边**。学18楼官方专景（场景 `10221973`，[r](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/69255117/imgs/mobile_r.jpg)、[u](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/69255117/imgs/mobile_u.jpg)）由北反看，校医院屋顶外仅露出一片同向浅石板；树冠遮挡，不能全宽、逐层核对。
- 将 102 三张立方图在局部整流，取东、北两条屋檐的近水平消失方向作转角配准（约相差 90.3°）。按原模型东北锚点和原有估计层高投回局部坐标。范围保守选东边两列，板宽和缝距是视觉估配，不是测绘。
- 校方[餐厅公告](https://bm.cugb.edu.cn/ddgjhyzx/c/2026-09-20/857707.shtml)写明汇海餐厅一层入口在北侧，但不能确定透视里的具体开口、牌匾与台阶。本批不改北面低区，不新增餐厅门牌或构件。

## 可复现与检查

在 `refine_conference` 之后运行 `apply_conference_north(scene, parent, layers)`。由代码生成 184 块原材色石板（可按连通片逐块编辑）与一个微内陷胶缝底。石板背面插入原墙，未改墙体尺寸、塔高与屋顶。不裁原有窗数据：只给指定两列各六层的旧玻璃、窗梃、窗台添加可逆遮罩。屋檐、原东洞窗、地坪和原档案物体都保留。

`check_conference_north(scene)` 重开检查旧数据复显、保留基面贴合、石缝内凹且非绘线、东面格窗未变、北面低区和余下旧模型未变。使用 v52 正式成品做整场只读对照、另存的小 B023 验证场景实际重开。局部预览无邻楼、绿化、全景纹理，不代表更改了它们。
