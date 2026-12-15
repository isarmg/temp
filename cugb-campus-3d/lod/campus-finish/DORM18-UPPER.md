# B013 学18楼：南墙中高段可见高竖栅

现模型栏杆高约 0.94 m，只在阳台腰部。学18楼专景和校医院旁三个机位显示，已核南墙多排阳台的主要识别特征是**下方数道深银横护杆，上段密排灰白竖杆直达上层板下**，竖杆间仍通透，可以看见后面的阳台与铝框。

此次只改门廊上方中央偏东，沿用原模型四跨六排的位置（现模型南墙本地横坐标约 17.24–34.27 m，层板名义高 12.91、16.01、19.11、22.21、25.31、28.41 m）。这些是现模型定位，不是实物跨距、标准层标高或整楼计数。未重新布置任何立柱、层板和洞口，不改总高度 44.75 m、现有门廊及其低两排、南墙两端、最顶排、其他立面和西界。

## 公开证据及局限

- [校方全景校园](https://www.cugb.edu.cn/qjxy.jhtml) 学18楼正对南门专景 `10221973`（[顶面](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/69255117/imgs/mobile_u.jpg)、[b面](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/69255117/imgs/mobile_b.jpg)）：四方形天窗门廊上可辨灰白顶栅、深色横栏及背墙；最高几排受太阳过曝，左右有树，不拿来推计最顶或端部。
- 校方 100（`6664818`，[r](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820819/imgs/mobile_r.jpg)、[u](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820819/imgs/mobile_u.jpg)）补充中段多排，对照 101（`6664817`，[l](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820820/imgs/mobile_l.jpg)）和 102（`6664816`，[b](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820821/imgs/mobile_b.jpg)、[r](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820821/imgs/mobile_r.jpg)），以白色架、黄侧墙、校医院玻璃为拓扑锚点。三处与门廊近景不是重复照片；102 的左下块受校医院挡住，只拿可见部分作对照。
- [后勤 2023 南侧施工通知](https://hqjt.cugb.edu.cn/c/2023-05-31/780705.shtml)和[校方 2025 宿舍阳台检查](https://www.cugb.edu.cn/xynews/50314.jhtml)补充身份与时期；新闻照片多为室内，不作外立面跨数证据。

## 可复现和测试

在 `apply_dorm18_south` 后调用 `apply_dorm18_upper(scene, parent, full_layers)`。六个按排整理的 Blender 原生网格，竖横各杆件可按连通片选择编辑。仅该范围旧矮杆被可关闭的顶点遮罩屏蔽；旧数据与门廊低区的原遮罩均保留，两个遮罩覆盖不重叠。环境照、邻楼和宿舍室内不是本次建模对象。

`check_dorm18_upper(scene, full_layers)` 重开核验点位、玻璃/暗墙可透缝看见、栅顶与原楼板接触、两侧与原柱搭接、低门厅和其他侧面原视线未变，以及关闭本批几何和遮罩时旧矮栏可恢复。
旧 `check_dorm18_south` 若仍按仅一个遮罩预期网格面数，可只在执行旧阶段验收时暂停本批两处 MASK（不关闭原低区），或在旧面数基准中把不相交的高蒙版顶点组也扣掉；不需更改旧南门网格。
