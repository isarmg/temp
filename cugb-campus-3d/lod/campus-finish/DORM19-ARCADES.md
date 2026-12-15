# 学19楼（B012）东西翼底部局部架空

用户现场确认：东西侧各有一段底部架空，只有柱，**不是东、西整个长面、不是端头，也不是拆掉中央门厅**。模型切开两条独立穿堂，不贴黑色贴片伪装开口，不在开口内补墙、玻璃门、房间。

| 可追溯照片 | 能确认 | 不能照搬 |
| --- | --- | --- |
| 校方全景 076 / 6664842 [l 西侧](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820795/imgs/mobile_l.jpg) · [f 东侧](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820795/imgs/mobile_f.jpg) | 南庭内往西/东看，有暖橙方柱、上方整块顶板、柱间亮处与纵深；中部门厅为玻璃暗石，下部两穿堂上方可见独立封窗。 | 没有楼层剖面；柱后精确布局、深处横梁、外墙面真实口宽不完整。 |
| [075 / 6664843 b](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820794/imgs/mobile_b.jpg) · [078 / 6664840 f](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820797/imgs/mobile_f.jpg) | 一近一远的露口、墙身与方柱对照，不将入口整墙挖掉。 | 078 外口有树遮挡；076 内口方位约束优于外口。 |
| [088 / 6664830 r](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820807/imgs/mobile_r.jpg) · [校方楼介绍跟图](https://www.cugb.edu.cn/xyfg2/39118.jhtml) | 靠中北门较北相邻段仍有外墙和窗；南庭已有砖墙和中心围合。 | 不能按校方总楼层口径推断开口跨几层。 |
| [学校 2026 防汛演练新闻](https://www.cugb.edu.cn/xynews/51419.jhtml) | 地下一层另有实际围合服务门厅。 | 不把防汛门当架空入口；未在这一批建地下商铺、停车场或室内。 |

按 076 元数据北向 −30.94°、两内凹庭角与内口两边的像素近似交会，模型相机 XY 约 (188,284.5)；西、东开口区间分别用 Y=287.15–298.20 和 288.70–298.94 m，净高标高分别估 5.05 和 4.80 m。两侧不是照镜像。实图支持低部一处通高空间，不支持把三层或整个侧墙标为空。贯通深度在原翼墙上取值，内部柱排位置与外口细位置为视觉估形，不是结构图纸。

集成 `apply_dorm19_arcades(scene,parent,data=None)` 放在 `apply_dorm19` 之后，原 B012 足迹/屋面和源网格不改：隐藏差集刀体可单独编辑或禁用；原泛化示意近地窗和南庭附属构件仅在开口下局部遮罩。验收 `check_dorm19_arcades(scene,data=None)` 对东西各用多高度双向射线验证真实通透，同时检查方柱接地、上部实体、两端围合与中间主体，文件重开后重复。过梁窗框残段和连续浅色线见[独立校正](DORM19-LINTELS.md)。
