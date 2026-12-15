# B012 学19楼 · 东返内角旧白挑片

这是南庭 i6 的一条近 i7 窄接缝，不是 i7 的赭色开敞柱梁列，也不是 i6 远端玻璃及真外机。校方 [076 为主](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820795/imgs/mobile_f.jpg)并接[向上](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820795/imgs/mobile_u.jpg)：最近一组真暗灰双窗形成连续边，并不悬着一列单独的浅色挑板。 [075 斜看](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820794/imgs/mobile_u.jpg)可对照开敞竖列与更靠外的真实白色外机。 [077另站](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820796/imgs/mobile_b.jpg)能复核远端宽窗体和相邻桥架方向，但近 i7 接缝有侧墙遮挡，不能给隐藏处定构件或定尺寸。

实际模型中的白片来自旧的 `凹庭开敞竖带 · 浅挑板`；同模板的竖栏/横栏还留在 i6 局部纵尺约 0.8–1.73 m、离原墙面约 0.7–0.825 m 的狭区。新组件只对这四份旧可编辑网格做一把可关的局部差集，撤掉较高 11 排的游离白板和栏，再裁去同接缝的五处旧横向浅饰条短剩端；不删除其他暗后界，更不改真实双窗、窗沿、外端空调、低窗、B1 梯、车库或屋顶。所有坐标为模型边界，不作为房屋实测尺寸。

集成 `apply_dorm19_east_inner_ledge_correction(scene,parent,layers=None)` 放在 i7 东角、南中墙和 i8 之后；重开调用 `check_dorm19_east_inner_ledge_correction(scene,layers=None)`。旧件原数据未删除，关闭差集即可原位恢复。55条旧白板、88条旧栏及15处横饰短剩端的正控制逐条通过，另外619个未改面和屋顶射线对照保持不变。
