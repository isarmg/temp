# B012 学19楼南门 L 型侧梯

用户确认南门两侧各下到 B 层、均为 **L 型**，并指出此前路线反了，明确要求 **先竖再横**。本版替换此前直跑及反向候选。保留原南门中间八级上行、柱、雨棚、门窗和其它朝向。车库是临中北路的机动车入口/出口，单独维护，不能和这两个行人梯相接。

校方 [076 左](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820795/imgs/mobile_l.jpg)、[076 前](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820795/imgs/mobile_f.jpg)和[076 右](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820795/imgs/mobile_r.jpg)是相邻立方体面，合起来能确认沿楼的斜扶手及广场银围护位置，但不能以遮挡中的斜线代替用户对路线的纠正。不同机位 [075 右](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820794/imgs/mobile_r.jpg)与 [075 后](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820794/imgs/mobile_b.jpg)复核两段外沿位置，但掩挡拐下去的第二段。校方[防汛照片](https://www.cugb.edu.cn/xynews/48762.jhtml)和[次年照片](https://www.cugb.edu.cn/xynews/51419.jhtml)可确认负一层外廊及服务场景，不能用于识别这两跑的具体转角。

**拟合范围**：按原方向图整体反向理解用户指正：靠楼这一端先走竖向短跑，落真实 90°中平台后沿南墙横向下，西侧走向西外端、东侧走向东外端。起步点在原黑石裙墙外，不让原墙或铺面盖住可走空间。两侧起点、平台位和井宽独立，级数仍为估配的 3+10、合计约 2.02m落差；具体落点、比例、踏步数及深度不是现场尺寸。这套来源没有同时看到两边井底，不补 B 层门、室内路线，也不称照片证明精确镜像。

接口仍是 `apply_dorm19_b1_side_stairs(scene,parent,layers=None)` 和 `check_dorm19_b1_side_stairs(scene,layers=None)`，从源重新构建时应直接替换旧模块，不能叠加保留直梯。新两处裁刀为可逆闭合壳；只差集原地表和场景底板，中央八阶、窗和护墙不变。专项检查两跑确实正交、转角平台四角可落脚、每步无遮挡及连续通路、随跑扶手、原广场边界与地板可恢复，同时复核原八阶/雨棚/东西架空。
