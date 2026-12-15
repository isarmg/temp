# B029 教4楼｜西端整面立面

沿原教4楼西墙（B029 / w381398540、约 20.26 m）重建从北到南的六个窗轴：两端窄，中间四轴宽，实景可见三排窗。新增 144 个可编辑网格；包括暗灰石勒脚、连续浅石腰线、细砖和窗间肋、两型石窗裙、可辨的两扇外开窄窗及深灰落水管。**这是教4西墙整面，不是教4整栋或另一个正门。**

## 可核对来源与取舍

- [010/6664908 f](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820729/imgs/mobile_f.jpg)、[010 l](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820729/imgs/mobile_l.jpg)、[010 u](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820729/imgs/mobile_u.jpg)为校方校园全景：用 yaw −35°、pitch 13°、101° 水平视角重投影，能看见西墙左右转角、四组宽墙间的窄端窗及三排金属深框，上排石窗裙较高，下排裙上是横长收边。照片右侧两扇窄窗可辨外开，其余不猜开启状态。
- [同校 009/6664909 l](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820728/imgs/mobile_l.jpg)从摇篮路近西南角旁证：该较短西墙接向原有临路面，石基、浅腰线与红砖转角连续，不是 013 北凹面，也不是 040 东南短墙。 [校园建设处 2022 教3、教4楼改造](https://xyjs.cugb.edu.cn/c/2022-09-21/766575.shtml)只作为时段、建筑身份及材料旁证，不借这个斜照另建一面。
- 六个轴距、标高及石构件宽度用实景比例在旧楼体坐标中估配，**不是测绘或新增对楼层总数的判断**。可编辑窗洞只做外观深度，没有贯通墙体；衣物、车、背景绿植与观察点遮挡不随照片投射。没有新增门牌、空调、屋顶、道路或入口。

## 旧件与重新打开检查

应用 `apply_teach4_west(scene,parent,layers)`，检验 `check_teach4_west(scene,layers)`。原南门与标牌、东短面、北凹段不改。施作前在 v46 的西向 8 组标高、19 个沿墙位置共 152 条射线均命中原楼体裸墙；旧示意附件早已被原模块隐藏，本次不修改旧附件或隐去其他墙。独立检查 `check_teaching_24.py` 仍核对旧罩面数量，只将带 `B029西脸全景实证` 的新增几何排除在旧罩面名录外。

从正式 v46 裁出 B029 的 98 个原对象，走独立生成入口并重新打开通过：36 个窗玻璃点、36 个窗框、18 个窗沿、8 个石裙凹线、33 个贴墙点、27 个腰线/勒脚/檐口与落水探测、2 个外开片。全场输入中 98 个原对象的顶点、面索引、位置、材质指派和可见性均未改变。两类石材沿用旧南端实物组的材质；细砖由 Blender 节点生成，不贴实景照片。

```sh
F=lod/campus-finish
L=lod/conference-east/scope-layers.json.gz
blender -b previous.blend --python-exit-code 3 -P "$F/refine_teach4_west.py" -- "$L" teach4-west.blend
blender -b teach4-west.blend --python-exit-code 3 -P "$F/check_teach4_west.py" -- "$L"
blender -b teach4-west.blend -t 2 --python-exit-code 3 -P "$F/render_teach4_west.py" -- "$L" preview 24 980
```

正视图在单楼测试场景渲染，去掉了实景中的前景遮挡，只展示模型本身；总装的环境和相机不改。
