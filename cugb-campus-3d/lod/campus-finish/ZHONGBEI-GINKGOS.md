# 中北门内学17一侧银杏

- 用户现场确认中北门一排为银杏。[学校全景](https://www.cugb.edu.cn/pano/qjxy/b/) 088 / 6664830，l 面同见中北门内向校训、方牌和学19的楼号，锁定视点；f 由中北门内沿中北路向南，西/学17一侧在画面右；r 面清楚展示这一侧铺路边未被栏杆压住的连续树脚、白涂树干和树穴。[校庆官方秋景图](https://bm.cugb.edu.cn/70xq/upload/resources/image/2022/09/23/207784_700x700.jpg) 从反向复核沿学17红楼路侧的黄冠与远处同一门；[2025校方秋景](https://www.cugb.edu.cn/dgsh/49985.jhtml) 提供校园内扇叶形态的近照，但不将该单张近照当地理定位证据。全景相同路段对面的树未被识别为本排，未变更。
- 仅在学17的道路西侧添加紧凑一列，区段世界 y=270.8–308.65，距原 OSM 中北路 w136728280 西边约2.2–2.5m。选六个清楚树脚段位拟合，间距、偏移、8.6–10.15m模型高度与冠径均未做逐株测量；不对学校全段银杏株数作结论。位置在旧铺装步行线外，树脚以真实总装地面射线为准。此处原模型没有重叠旧树，不删任何对象或改地面、草坪、路面、邻树、门楼、东门等其他部分。
- 使用不同但固定的种子生成挺直又略有倾向的主干、白涂基部、灰褐纹理和层次不规则的斜向上分叉。默认夏叶四级绿色，利于与原场景统一。每株3360片几何扇叶都有边缘浅波、中心缺刻与折面，非球冠也不是图片贴片；六株可整体移动，枝干、叶片为独立可编辑网格。模型含少量为远视距易读而放大的叶片，不作为植物尺寸样本。

## 生成和复验

总装在同一主场景的门楼及道路对象已加载后、保存前执行一次：
`apply_zhongbei_ginkgos(scene, parent, layers)`，无需任何额外贴图或字体。独立命令：
```sh
F=lod/campus-finish
L=lod/conference-east/scope-layers.json.gz
BASE=/path/to/gate-integrated.blend
NEW=/path/to/ginkgos.blend
blender -b "$BASE" -t 3 --python-exit-code 7 -P "$F/check_zhongbei_ginkgos.py" -- baseline /tmp/ginkgo-base.json "$L"
blender -b "$BASE" -t 3 --python-exit-code 7 -P "$F/refine_zhongbei_ginkgos.py" -- "$L" "$NEW"
blender -b "$NEW" -t 3 --python-exit-code 7 -P "$F/check_zhongbei_ginkgos.py" -- final /tmp/ginkgo-base.json "$L"
```
