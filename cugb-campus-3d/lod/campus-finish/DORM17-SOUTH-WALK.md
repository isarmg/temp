# 学17楼南墙—学2楼北墙 · 东西向灰石夹道

源范围为 OSM `w868296017` 的局部，夹在 B021 南面和 B059 北面之间。与学17北院铺面、西草坪、教工餐厅东南院面、学2/学1新通道、求真路西口独立。查正式 `owner-scope-exclusions.json`，B021、B059及 w868296017 均不在排除范围。

- 校方[092/f](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820811/imgs/mobile_f.jpg) 向西见学17南墙一侧黄白双边漆和灰石，反面[092/b](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820811/imgs/mobile_b.jpg)向东看同一夹道，大幅浅灰长方石板、学2侧细方砖升高带及白线/低石缘清楚。邻站[093/f](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820812/imgs/mobile_f.jpg) 和[093/b](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820812/imgs/mobile_b.jpg)从另一处互证街向和连续道面。四张2500²原图实际获取及查看；两站非同一机位。
- [2026年学2楼北侧照片314450](https://hqjt.cugb.edu.cn/upload/resources/image/2026/09/08/314450.jpg) 与[校方改造说明](https://hqjt.cugb.edu.cn/c/2026-09-04/856787.shtml) 确认学2侧低石缘、红墙旁细灰砖停车带及白边线仍在；该照片未清晰显示学17侧黄色线是否改画。因此学17侧黄白漆为旧图可编辑估配，不宣称2026当前标线完全核实。为不把旧设施定格为常驻，本次没有增加车辆、路障、车位编号、临时标志、检修盖用途或所谓消防净宽。

原图 SHA-256:
- 092/f `1ede171381fe596c7f415d1aef1bf8977c66f2f542162cd479a27cb642113d52`；092/b `2129a3162e402b6e29c8fa3039aea5bd6b0635aaa96a65a5a2fd992890cad894`
- 093/f `ddd66d9c86c96fa79ea76d9bb3a64e43e0f2dcb919acf5ed510ff8e41fd3782d`；093/b `912f2cd9dac1b71b3632fd0d78dc09b1bfedb812b1f8c0485478129d4d86a788`
- 314450 `0678739b3017af94612bac35e082227c0f2df80e2820a7b8782f4657db786ad5`，4032×2688，原件在上一批已实际读取，继续作为当前证据。原图片不入工程。

原 w868296017 名义5m缓冲与两栋楼边界有重叠，不能用它断言建筑夹道实测宽度。原B059北墙(58.333,260.257)→(113.132,261.928)、B021南墙(62.938,264.197)→(110.248,264.480)之间保留两侧构件避让，沿 X64.00–109.65，45.65m 内铺面实作近墙面间可见区域，软件中约2.2–3.4m宽而非实际量尺，未通过挪楼或建筑缩放来配合照片。主面厚实体、旧路上方9mm实际高程、两端0.38m缓变回原路面。浅灰砖采用0.60×0.32m名义程序化材质；黄白线与顶面共面，无凸起独立漆片。

B059侧低铺装两段 X70–94.25、100.35–109.30，其0.59m宽为模型窄带，避让原两处北门三级阶。低灰石缘及白线在同一可编辑闭合实体中，近门阶口与段尾平顺降接主面。原路不删不改不移动；不挡原北门阶，不延伸到中北路已有西支口回归采样范围。原楼体、通风格栅、北草带、学17西草坪及树木均不编辑。

Blender4.3.2以真实 scope-layers 道路数据生成单独局部底模，原主路标高0.05328m，3个新增闭合网格、7中心通行及2侧缘探针通过；未重开整校。

集成：`from dorm17_south_walk import apply as apply_dorm17_south_walk`，在 B021/B059墙面和道路后调用 `apply_dorm17_south_walk(scene,data)`；统一回读 `from dorm17_south_walk import check as check_dorm17_south_walk`，`readback["dorm17_south_walk"]=check_dorm17_south_walk(exterior)`。
