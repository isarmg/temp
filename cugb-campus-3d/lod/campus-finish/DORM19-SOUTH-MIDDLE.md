# B012 学19楼 · 南庭中墙五组窗带与独立低屋面

## 看见了什么

- 校方 [076 左面](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820795/imgs/mobile_l.jpg)、[076 正面](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820795/imgs/mobile_f.jpg)和[向上](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820795/imgs/mobile_u.jpg)拼看，两侧开敞柱梁格之间，居中的赭墙分五跨：上部六排，每跨两扇独立窗及深灰竖肋、浅框、暗的窗下竖带内水平线；下部三排，每跨两扇低窗，第三排每扇下方一块室外机。最顶上只露细压顶和稍高的灰肋。不是此前连续到两翼高度的 14 层白盒模板。
- 校方 [075 右面](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820794/imgs/mobile_r.jpg)和[向上](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820794/imgs/mobile_u.jpg)是另一摄影站，确认上段层数、向后进深、两边墙柱有高度差。灰肋间有可辨暖赭竖缝，荷载和构件装法不作推断。
- 成府路侧 [089 左面](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820808/imgs/mobile_l.jpg)，以及[独立北面老照片（2012年发布）](https://yz.kaoyan.com/cugb/zixun/13/378339/index_13.html)皆可辨低中段连到北退进墙及高两翼。老照片仅核体块高低，不判断今天的立面材质。2026-01-11 Esri World Imagery/Vantor WV02 影像视觉对照仅帮助辨识独立连续平面与两翼在平面上的错台，不推断标高，也不上传商业底图、裁片或校方图原件。

## 实现边界

保留两翼主体及 i7 东、西原位13格，不改南门八级上行及两侧先竖后横的 L 梯、B2 机动车入口、道路或树木。原 i7 中部凸窗盒、窗框、跨格窄条和原砖面按中部范围可逆停显；保留底部主体及原门、棚、造型。三处能藏到棚后约 4.23 m 的旧错误窗碎片随整块旧模板停止显示，没有只留下半窗。保存新南中墙构件后可继续单独选择或编辑网格、材质、颜色。

中央横跨真正切低原等高壳，不在旧高面下覆盖一张假屋顶。连续屋面约 33.68 m，南短压沿约 34.01 m，灰肋略高；左右原壳顶 44.79 m 保持。约 11.1 m 高差是照片分层与既有横向尺度的视觉拟合，不是实测楼高、层高或施工尺寸。屋面错台深度、栏板、外机大小和窗组尺寸也是可编辑的拟合。北中墙只剪超出低顶的墙头并撤掉相交的旧推测高窗**整个模板件**，不添半片窗；仍保留原低部窗带与北侧两翼，不把北立面或两翼屋顶算成精修。屋面设备、顶部栏杆与两翼屋面现状细部没有足够依据，均不新增。

## 集成与重开

`apply_dorm19_south_middle(scene,parent,layers=None)` 在南门、南庭东西返及 i7 东西开敞格后调用；`check_dorm19_south_middle(scene,layers=None)` 直接针对重开的场景。须同时采用这里的 `refine_dorm19_street.py` 验收差分：原北中 42.92 m 在四跨应由模板命中改为新低屋面上清空，保留同四跨的低窗、保留北翼各 16 个命中、三处老百叶；四跨各再取 5 个高处断面确认没有旧悬吊对象。新模块另外核两向天空、历史原始体量可恢复、120处中央屋面、角槽和入口原样。无需安装字体、图像纹理或外部文件。
