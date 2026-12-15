# 东北门东侧：两排平房与中间原通道

## 已核实内容
- 用户现场明确东北门东侧有两排平房、两排之间有路；本组件只重建这部分。校方[2021年检查](https://www.cugb.edu.cn/bdkx/41892.jhtml) 先写教1楼北侧平房区，再写近邻宝快递点，支持不能把旧地图里一个无名建筑盒直接改称快递站。
- [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) z19/y198500/x431582–431585（本区名义像元约0.229m）与 [Google 卫星影像站点](https://www.google.com/maps/@39.99164,116.34505,20z/data=!3m1!1e3) z20 附近独立比对。以东北门 n5920349970、海业商务发展中心西北角及教1楼北缘配准，能辨北排深浅连接的低屋、南排分成多段屋顶、其间东西向空带。图像采集日及精确屋顶高未知，投影角遮住部分边角；本组件长度、体深、坡度与3.1–4.2m标高是场景估设，非测绘。只使用影像画面作依据，不将原始影像纳入仓库、贴图或模型。
- 旧 B103/w1046074499 是一个约88×17m、估高15.2m的矩形，与该地段实物不符：只隐藏其旧盒体与命名对应的示意门窗等旧附件，并保留原 B103 归档标签、网格和地图 ID，建立独立可编辑低屋。精度只到屋面分段、墙体和中间通道；没有假造窗棂、入口和招牌。另避免改动 B032 海业楼、教1楼、成府路、东北门和南侧其它道路空间。
- 中间约3.18m的建模通行带从西接原 w627111141 南北路；保持横向前后畅通，没围挡、没封路。相邻南排至教1楼之间较低空间不着色、不填塞，亦非把地图上所有空带认成驿站。

## 快递驿站是另一条待定位事实
- [2024校方后勤](https://hqjt.cugb.edu.cn/c/2024-08-23/807923.shtml) 写「地大快递驿站」在东北门东侧小院；[2020校方后勤](https://hqjt.cugb.edu.cn/c/2020-09-15/667801.shtml) 写近邻宝同一便民区域；[2023校方检查](https://www.cugb.edu.cn/mtdd/43604.jhtml) 把东北门快递寄存处与海业楼分作两个事项。用户补充驿站由一条路改成。
- [2021较早沿旧路货架原照](https://www.cugb.edu.cn/u/cms/www/202109/30201104vtpw.jpg)、[2023同段红墙及沿右侧波纹棚原照](https://www.cugb.edu.cn/u/cms/www/202303/08111555zaxh.jpg)、[2022局部浅灰金属覆盖顶原照](https://www.cugb.edu.cn/u/cms/www/202209/301826336iba.jpg) 可证长条操作空间形态；单靠上述照片无法唯一锚固到哪条道路。其后用户明确北排靠成府路的小路是驿站，因此站本体另外建模，另见 NE-GATE-PARCEL-STRIP.md；不贴“近邻宝”老店招、不封中间路、不改 B103 名。

## 合并与复验
在主场景已有底图道路和 B103 时调用 `apply_ne_gate_low_rows(scene,parent,layers)` 一次，可在其他组件后执行。没有外部资产依赖。独立复现和验收：

```sh
F=lod/campus-finish
L=lod/conference-east/scope-layers.json.gz
BASE=/path/to/campus-base.blend
NEW=/path/to/low-rows.blend
blender -b "$BASE" -t 3 --python-exit-code 7 -P "$F/check_ne_gate_low_rows.py" -- baseline /tmp/ne-rows-base
blender -b "$BASE" -t 3 --python-exit-code 7 -P "$F/refine_ne_gate_low_rows.py" -- "$L" "$NEW"
blender -b "$NEW" -t 3 --python-exit-code 7 -P "$F/check_ne_gate_low_rows.py" -- final /tmp/ne-rows-base
```
