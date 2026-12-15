# B065 校史馆：从中北路看西立面

[临街实渲](museum.jpg) · [双扇门、雨篷和短坡](museum-door.jpg) · [竖排题字特写](museum-sign.jpg)

三个视角都来自同一个 Blender 场景。沿用 [中北路步道](ZHONGBEI.md) 的地面、树木和光照，窗上倒影来自场景里的对街建筑与树冠。没有把实拍照片投到建筑上。

## 为何是「校史館」

[档案馆简介](https://bm.cugb.edu.cn/archives/bggk/dagjj/)把新馆定位在中北路东侧，是三层独立场馆，面积 1,750 余平方米。[校园建设处的改造记录](https://xyjs.cugb.edu.cn/c/2022-09-20/760973.shtml)说明原浴室于 2022 年改造后交接。这里做的是北京学院路校区的新馆。

校方[落成报道](https://www.cugb.edu.cn/xynews/43252.jhtml)中的[正面近照](https://www.cugb.edu.cn/u/cms/www/202211/01230004az4r.jpg)能辨别墙上的实物字，不必根据新闻标题的简体字猜。面向东看，入口右侧凸出的南翼上有三枚独立的深色立体字，竖排从上到下是「校、史、館」。末字左侧有人字顶、内部横笔及下部折笔，区别于「饣」。中线接近凸出面起第二条竖缝，三个字分别落在从上往下前三道横缝附近。

每字是一个有厚度、可单独改形和移动的闭合 Bézier 曲线对象。手绘轮廓保留了「校」右部的收笔、「史」向右展开的捺和「館」食旁内的空隙。控制点在 `LETTERS`，字面宽高与缝线偏移在 `GLYPH_FIT`。这是按影像画的近似轮廓，不是校方字库或题字母版，不推断作者。

## 入口与街道怎么接

| 可核查的来源 | 对应模型 |
| --- | --- |
| [同次揭幕现场宽景](https://www.cugb.edu.cn/u/cms/www/202211/01225746ndpb.jpg)与上述近照 | 铜色双扇玻璃门、相对的方折回纹拉手、两侧菱格窄窗、双上亮。雨篷含 6 长、4 短变截面支臂，长臂开孔，夹爪托住玻璃。没有保留仪式背景板、红绸或人群。 |
| [校园全景](https://www.cugb.edu.cn/pano/qjxy/b/) 081/r、082/f | 北段墙垛、高窗、通高玻璃及南北两片立面的退进关系；上方浅暖灰面板有深色分层缝。 |
| 同一全景 083/l、084/l | 入口位置、右手短坡及两边金属扶手、低墙上的连续暗窗带。门前直接接既有馆前铺面，未再铺一层人行道。 |

r、f、l 分别是各站立方体的右、前、左面，并非地理方位。4 个全景面来自机位 6664837 至 6664834，原图摘要见[街道参考清单](zhongbei-source-faces.json)。两幅新闻照片的摘要保存在检查脚本中。无需下载这些图片即可建模，原图不随源码分发。

**取舍与估设。** 沿用 [OpenStreetMap 贡献者](https://www.openstreetmap.org/copyright)的 [w980542746](https://www.openstreetmap.org/way/980542746)，没有新建楼栋。西边线从项目坐标 (140.322, 195.684) 到 (141.053, 159.427)，长约 36.26 米。保留原 9 米体块和编号，隐藏冲突的旧示意门件。西立面局部按三层观感补至北翼约 11.4 米、南翼约 12.1 米。其余各面和屋面保持素面，不推断室内陈列或背面窗洞。两翼上部各按 28 列、8 行铺板，门框连侧窗约宽 3.55 米，约 2.07 米长的侧坡连接 z=0.162 米的铺面和 z=0.308 米的平台。尺寸、分格、颜色和反射率都是视觉拟合，铜色不代表已鉴定金属材质；不是现场测绘或施工图。

## 复现

在 `cugb-campus-3d` 目录执行。输入为已含中北路、东门及教 3 楼字牌、尚未加入 B065 细节的总场景（第 8 版）。新副本另存，输入不变。

```sh
blender -b --factory-startup --python-exit-code 7 \
  -P lod/campus-finish/refine_history_museum.py -- \
  --base /path/to/cugb-campus-integrated.blend --out /tmp/cugb-b065 \
  --width 1200 --samples 16 --views museum-sign museum-door museum
blender -b /tmp/cugb-b065/museum-study.blend --python-exit-code 7 \
  -P lod/campus-finish/qc_history_museum.py \
  -P lod/campus-finish/verify_integrated.py -- --rooms 21
```

若总场景中已经有「13 · B065 校史馆」集合，第一条命令追加 `--inspect`，只出图不再生成副本；第二条直接读取原总场景。静帧采用 Blender 4.3.2 的 Cycles 和漫反射颜色引导的双边滤波，在保存模型之后才启用。没有动画、外部字库依赖或额外插件。

重开检查覆盖 55 栋档案、21 个体育馆视点、118 个馆体细节网格、3 个馆名曲线和 3 台静态相机。除检查曲线方向、字序和离墙距离外，还用射线核实「史」「館」的 9 个字内留白确实贯通，从临街和特写两个角度逐字检查可见性，并沿三条线采样 543 点核对短坡与平台的连续性。若本地保留了参考图，可额外复核 6 项 SHA-256：

```sh
blender -b /tmp/cugb-b065/museum-study.blend --python-exit-code 7 \
  -P lod/campus-finish/qc_history_museum.py -- \
  --faces /path/to/campus --event-photos /path/to/events
```

前者按 `6664835/l.jpg` 等机位目录组织，后者保留新闻原文件名 `01230004az4r.jpg`、`01225746ndpb.jpg`。检查不联网。
