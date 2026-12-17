# B066 · 校史馆巷灰白楼南墙

底版：[正式 Blender 1900b66e690b](https://github.com/isarmg/temp/releases/tag/cugb-campus-1900b66e690b)。B066 / w980542747 紧邻校史馆北侧，西临中北路；B066 不是斑马线另一侧的校史馆（B065），底图历史功能注记也不作为当前楼名。原墙南面有一段 [3.14 m 西南玻璃返折](B066-SOUTH-RETURN.md)，但其余南墙仍为地图壳和示意窗。

## 两个反向原机位

- **巷内向西北回看：**[058 / 6664860 b](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820777/imgs/mobile_b.jpg)。右侧浅灰小方瓷与学19橙墙相邻，左侧边缘是校史馆。能见南墙全段的四道竖槽、每槽下部双格窗与中部百叶、上段实墙，地面独立的双高窗、远角有檐检修门、玻璃服务门。
- **中北路斑马线向东北顺巷：**[082 / 6664836 l](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820801/imgs/mobile_l.jpg)。从同一西南角的木檐返回定位湿作业瓷砖层带、靠西的窄窗叠列，以及向东隔开的四道竖槽、下窗和水平格栅；近角玻璃不由本次重建，车遮的东端门由 058 补证。
- 原生 2500×2500 正方体面 SHA-256：058/b `952071b74e0bb711b6663a95286a5048398fd14676027454a45fe8a25db5d48f`；082/l `d651be09dca4ef64e415368ba3aa47bd308d6a0947e4b92a8347c901f312b5e0`。以底模两端 (142.998, 204.311)、(172.141, 204.840) 与可辨压带作透视比较，四槽落点约 13.8 / 17.1 / 20.4 / 23.8 m（自西向东，沿 29.15 m 模型南墙，**不是实测**）。

## 构件及边界

19 个 Blender 原生网格：小瓷砖立面使用程序材质、不嵌照片；窗、带、门及托板有实体厚度；四道竖槽的上部保留瓷面，实际低窗和有通缝的水平百叶不互相替代。地面较西的玻璃门与较东的窄钢门独立，屋檐与门坎不建成实心窗。原示意网格不改原顶点，由单一可停用几何节点只过滤可核的 31 个南侧模板面。保留原西南玻璃与木檐及北门，旧屋顶轮廓、其余立面、校史馆、道路和树木不动。未做室内、临时车及招贴，不从单一拐角推全楼东侧、屋顶高差与深度。

## 构建与复验

将 `refine_b066_south_facade.py`、`check_b066_south_facade.py` 加入 `lod/campus-finish/`。在 `build_integrated.py` 原 B066 西面、南返折和北门之后调用 `apply_b066_south_facade(scene, parent)`，在 `verify_integrated.py` 的全量和 exterior-only 重开流程增加 `check_b066_south_facade(exterior)`。原西面/北门/南返折与原建筑接地校验继续保留。单独重开时运行：

```sh
blender -b candidate.blend --python-exit-code 7 -P check_b066_south_facade.py -- verify
```

另有在原底版直接执行的 `apply/reopen <候选.blend> <快照.json> <原 layers.json.gz>` 模式：指纹对比原场景对象，原封保留其余南窗之外的示意源和原西、北、东、屋顶射线；检查窗/框/竖槽/门/通风百叶、底槛接地和编辑网格封闭性。不把局部验收当作整个楼或正式新版的验收。
