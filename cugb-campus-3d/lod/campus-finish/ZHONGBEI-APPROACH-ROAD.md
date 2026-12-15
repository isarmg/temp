# 中北门内北段道路：学17与学19之间

## 核过的路向和横断面
- 仅改局部世界 Y=271.85–324.55m，北端留开门前横向车行开口，南端留开两侧支路。沿底图中北路 w136728280 原轴，不改南北通行方向，不推断箭头。东北门小院、快递站、成府路、摇篮路及大约 y=120 的同一平面路口，均未动。本段不想当然连接到旧校史馆步道北端（约 y=211）。
- [校方全景](https://www.cugb.edu.cn/pano/qjxy/b/) 088/6664830 f 由门内朝南：道路双黄与两边白线、贴路浅护栏、栏外自行车慢行带与两侧浅铺装；r 面展示学17沿街树脚和栏端留口；087/6664831 与088/l 导向横向路口及门，未把北段门口和南端斑马线当同一位置。
- [Google卫星](https://www.google.com/maps/@39.99137,116.34213,20z/data=!3m1!1e3) z20 和 [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) z19 与门和两宿舍粗配准，显示连续南北走向、两条窄边带、南端横穿及两端外侧支路。Google在若干截面有约70–79 px连续路面，对应0.114m/px约8–9m，树和阴影降低精度，不当作实测界址。照片仅作依据，原图不随交付。
- 浅色缘道留出各侧约1.4m慢行带，沿原模型5.5m车行带对称添加，小幅不对称仿照片边路，硬质通行宽在常幅处约8.33m。路外灰步道为约2.72/2.29m的模型宽度，从旧门楼坐标和既有银杏树脚避让；没有移任何树或屋体。西侧保留现有树穴，不拿铺装把树根盖掉。南端一处横道仅按航影定位与底图意图近似，护栏不盖横道或商业/宿舍实际方向。两端用约5.3m曲线收边回已有标高，不改原中北路资产；不为无法证实的外贸楼、停车路线和门槛画死围栏或拐角半径。

## 复现、集成和验收
在已加载 v37 底图，且中北门口和门内银杏均已加入后，调用 `apply_zhongbei_approach_road(scene,parent,layers)`。该组件可顶层或父集合内生成一次。不使用贴图外部依赖。

```sh
F=lod/campus-finish
L=lod/conference-east/scope-layers.json.gz
BASE=/path/to/v37.blend
NEW=/path/to/north-road.blend
blender -b "$BASE" -t 3 --python-exit-code 7 -P "$F/check_zhongbei_approach_road.py" -- baseline /tmp/north-road-base.json "$L"
blender -b "$BASE" -t 3 --python-exit-code 7 -P "$F/refine_zhongbei_approach_road.py" -- "$L" "$NEW"
blender -b "$NEW" -t 3 --python-exit-code 7 -P "$F/check_zhongbei_approach_road.py" -- final /tmp/north-road-base.json "$L"
```
