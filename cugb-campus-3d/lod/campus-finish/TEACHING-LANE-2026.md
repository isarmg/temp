# 教2与教3夹道 · 2026灰石板局部

[后勤2026年暑期维修综述](https://hqjt.cugb.edu.cn/c/2026-09-04/856787.shtml)的[附图“教二楼周围路面维修”](https://hqjt.cugb.edu.cn/upload/resources/image/2026/09/08/314527.jpg)朝东，左侧教2 B009 / w171762556，右侧教3 B008 / w171762555；相邻砖墙、米白腰线、灰石勒脚与[官方校园全景](https://www.cugb.edu.cn/pano/qjxy/b/) 015 / 6664903 b 面、016 / 6664902 b/l 面的道路关系吻合。参考图只用于观察，不作为素材贴图，不嵌入或分发。

这段通行面在完整与裁剪后底图均没有独立 OSM way。邻近的 w437731460/461 不代表此段，不能改它们的材质。本组件仅在既有校园平面上接入 14.60 m 的短铺面，范围 x436.80–451.40 m；宽 3.75–3.90 m、灰长板缝间距和铺装两边均为视觉拟合，不是测绘、也不代表整条通道宽度。交错板纹采用可编辑程序材质，细灰色石边与路中同高，不砌挡脚路坎、不引入围挡和未经核定的草带。两个方向各保留可走的平顺衔接：原地表 −0.020 m，铺板主体顶 −0.013 m，两端各 0.46 m 渐落至 −0.019 m（与原面名义高差 1 mm），组件下缘 −0.027 m，避免悬空。此处标高是模型标高，不是现场量测值。

不会移动、替换或隐藏既有地表、道路和建筑，不改教2南门、教3东门、教2东侧旧砖步道及旧路缘，也不触及任何外墙石勒脚。只新增 2 个本地可编辑网格：石板与低石边。

较东的可见端头另见 [教2教3夹道东端](TEACHING-LANE-EAST-TERMINAL.md)；该组件与本文铺面保持分离。

## 复现

总装入口 `apply_teaching_lane(scene, parent, layers)`；验证入口 `check_teaching_lane(scene, layers=None)`。单独：

```sh
blender -b v30.blend --python-exit-code 7 -P refine_teaching_lane.py -- --project ./cugb-campus-3d --out teaching-lane.blend
blender -b teaching-lane.blend --python-exit-code 7 -P check_teaching_lane.py -- --layers ./cugb-campus-3d/lod/conference-east/scope-layers.json.gz --base v30.blend
```

重开时测试石板、两侧石边、相邻未改地表、两端坡化、入口/道路净空与原东侧步道标高；带 `--base` 比对建筑和道路等全部原主场景对象的名称、父子关系、位置、可见性、材质槽和网格。此组件无需渲染。
