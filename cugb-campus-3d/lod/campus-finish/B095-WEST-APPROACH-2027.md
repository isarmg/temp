# B095 西运动场看台 · 西北入口外浅灰石铺通行带

## 独立实景定位及保守边界

- 校方2023年10月上传的[保卫处69064699/r](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/69064699/imgs/mobile_r.jpg)向北沿看台西长墙回望，左邻中北路停车与分隔栏，右邻白色落地大管架、窗及花池，居中明确为连续大块浅灰矩形错缝石板。[同站b面](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/69064699/imgs/mobile_b.jpg)显示同一石面近景、暗铺带和未配准门阶；不把门阶位置外推。
- 独立[体育场门口69066646/b](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/69066646/imgs/mobile_b.jpg)从中北路对向视点看到同一看台西北角、北端外梯、首跨波浪棚和运动场入口，路边浅灰石面实际开阔连续。[体育场刚进入69066375/f](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/69066375/imgs/mobile_f.jpg)从场内反向看到门外灰色铺面与中北路，且内场红色地表明显不同。四张均完整下载并目检原2500²图，原图及影像瓦片不入仓。
- Wayback 34007、49999、12718原z19瓦片（x431579–431580 / y198504–198505）以工程EPSG:32650原点443707.894406,4426706.448431变换核对相同中北路和B095足迹；三期均见北端浅色明露硬地，南侧两个较早版本出现树冠遮挡。已有GPS/航影配准米级误差，不使用像素位置宣称厘米测绘；冬季影像只核硬地范围，不凭影像推材质。来源哈希及直接URL见 `b095-west-approach-evidence.tsv`。
- 实际官方15完整主场景11385对象中，原B095西墙北端原点(155.306,75.453)，原26个管柱轴可读；原中北路真实东路缘在y69和73分别约x134.632、134.540，原路顶z=.0534量级；该路缘以东、B095以西的范围原主场高低实际探针均命中地表z=-.02。原模型尚无上述浅灰石面。最初目标约19.33m会涉及影像树冠覆盖；现只采用y≈67.36–79.50，沿原道路东边内退4.0m至9.75m（5.75m宽），名义长12.144m/约69.826㎡。此位置落在三期可见明露区，保留靠原路停车/树及近墙花池带。新实体为短证据段，不声称完整人行道、北门确切界线、无障碍设计或尺寸测绘。
- 不增加停车位、护栏、岗亭、井盖、树穴、门扇、窗、屋檐、门阶或任何无法定位的临时设施，不碰用户排除区。原运动跑道、看台根/外梯/窗及原中北路几何、地表与相邻植物保留。顶面z=.067、底面z=-.025为贴合现有模型的估示铺面，不声称现场高程；程序矩形灰石材质有真实视觉依据，不复制原照片纹理或逐块模拟瓷砖。

## 真实模型与冷重开

官方15发布模型 [cugb-campus-5403110f65ac](https://github.com/isarmg/temp/releases/tag/cugb-campus-5403110f65ac) SHA256 `5b4c9e581eef955a3cc7a785e6095d2de062c0085105476564049c3a55d8f5d4`。完整主场实际预读日志SHA256 `b452cc1ea60469ddb4a1ad35d855f0d41d766506861b930cd57e27bd384cc468` 显示路缘外原地表及所有低位附近候选。为独立增量验收选择性附入原看台八实际细化集合、原根、原中北路、地表、树干/GN绿篱、长椅及精确原Sentinel平面（默认关闭），不重建这些原始网格。

实际Blender4.3.2应用生成一闭合正体积可编辑网格；480真实原地表支持和480新增实际首击射线、15条原路及边界外控制、2个其他可见物理网格空间候选BVH无相交；唯一保护接触为原地表被薄铺层承托。新范围每顶点通过原用户校界 `inside`。原西墙门窗检查、原西侧落地构架4闭合网格及26柱位原检查均继续通过，80原网格点面、材质、世界矩阵及显隐签名均保持。实际保存后独立冷重开一致，最终夹具SHA256 `68941c51433623295b458c44b5d808966f7fbd79656570d44a08c40e1233cfc8`。不是整校园正式构建通过证明。

集成入口：`from refine_grandstand_west_walk import apply as apply_grandstand_west_walk`；只在原看台西侧围合和北端门窗后调用 `apply_grandstand_west_walk(scene)`。回读 `from refine_grandstand_west_walk import check as check_grandstand_west_walk`、`readback["B095_west_approach"]=check_grandstand_west_walk(exterior)`，保留原所有看台、跑道、校界检验。

首次应用日志SHA256 `9299562aebb15923dd965b98cd1a6885805d69fd48358bc13d995599a2e2a630`；独立冷重开日志SHA256 `f28e4f91f346b5081e91ffe82f70feeecab8cdd14f1be3aecc36f0d786582a37`。
