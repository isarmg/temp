### B105 地调楼（教14楼）及 B019 探工楼（教12楼）

- [校方校园图](https://www.cugb.edu.cn/pano/qjxy/b/assets/60ajkOumea7/image/38117b200893ff3db6966390bc5f11cav5.jpg)与 [学院路校区实景](https://www.cugb.edu.cn/pano/qjxy/b/)双重定位，楼号按校图及门牌，不套用旧底图易混淆的楼名。站点方位按全景热点的 `(ath - north) mod 360°` 估计，f/r/b/l 为站内立方体面，非地理方位。
- **教14楼**（w1213749876）：6664917 东侧“地调楼”热点约 264°，6664859 西侧同名热点约 34°。6664917/r,b 与 6664916/f 可见深灰石基座、浅色板材、东侧竖向玻璃入口及横带、玻璃挑篷、右侧坡道、空调金属护罩；6664859/f,r 可见西侧两道入口。6664915/l 的“教14楼”蓝牌和底层通道与 6664860/f,l 互证。6664843/f 用于校对北端山墙。
- **教12楼**（w299166720）：6664844/b 的转角蓝牌可辨“教12楼 12”。该站立方体 b 面中心朝约 127°，可见北立面、西北侧门及转角折窗。6664845/b,l 从东北侧交叉确认东侧窗轴、白方砖及浅蓝水平分带。6664916/r 从西南侧见高出屋面的角部墙肢，并可辨屋面细栏。未因旧底图的地调楼重名将两栋合并。
- 依据原四边形作双线性定位，原实心体量通过可逆遮罩改为细化层，保留根对象及编号。沿用原图层墙身估高；外檐和屋顶构件、开间尺度、窗格、机位、管线与不清晰面均为视觉拟合，并非测绘。未识别的单位铭牌留白。模型不含原全景、外部字体或照片贴图，无动画。

#### 复测

`build_integrated.py` 已在教3楼和综合教学楼装配后调用一次 `apply_teaching(scene, data)`。无需对已装配的文件重复执行。蓝牌上的数字及汉字以简化笔画示意楼号，不是实际字体的精确复刻。

从 `cugb-campus-3d` 目录重建并生成四张静帧（输出到独立目录以免覆盖已有预览）：

```sh
blender -b --factory-startup --python-exit-code 41 --python lod/campus-finish/build_integrated.py -- \
  --out "$PWD/review-teaching" --width 960 --samples 28 \
  --views teaching-14-entrance teaching-14-passage teaching-12-north teaching-12-angle
blender -b review-teaching/cugb-campus-integrated.blend --python-exit-code 41 \
  --python lod/campus-finish/verify_integrated.py
```

检查楼号及父级关系、边界、原体量遮罩和网格有效性；另用 1.65 米高水平射线双向检查南端走廊通透性，并验证相邻墙面确实能阻挡射线。

文档中的参考图是场景真实渲染，不是全景图裁片。相机位置 → 目标（世界坐标，米）及焦距如下：

- [教14楼入口](teaching-14-entrance.jpg)：(210,245.5,1.91) → (202.9,244.45,3.19)，15 mm。
- [教14楼南端通道](teaching-14-passage.jpg)：(215.1,206.93,2.13) → (204.4,210.4,3.03)，20 mm。
- [教12楼北侧](teaching-12-north.jpg)：(241.3,270.8,2.26) → (250.2,260.3,4.18)，23 mm。
- [教12楼东北角](teaching-12-angle.jpg)：(294.8,272.6,3.45) → (273,254,10.85)，23 mm。
