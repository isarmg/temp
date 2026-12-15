# B016 图书馆：南平台双侧楼梯与平台下层门窗

这是接在[南翼石基](LIBRARY-RETURNS.md)之后的独立一批，补的是南平台东西两侧，不是楼体东、西墙原有的小门。**下层门前是地面，侧阶通向大阶上方的一层平台，二者分开**。不修改中轴大阶、彩绘、门厅短阶、玻璃和馆名字墙，不搬动树、道路或周边建筑。

## 全景核对

- [西侧 004/f，6664914](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820723/imgs/mobile_f.jpg)可辨下层两扇小窗、门上挑檐、门旁浅色竖栅及侧阶。[005/l，6664913](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820724/imgs/mobile_l.jpg)从侧面可区分下段、平段、上段石墙和金属扶手，不是平直斜坡。
- [东侧 010/b，6664908](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820729/imgs/mobile_b.jpg)反向可见侧阶、竖栅、下层门和两扇小窗；[009/b，6664909](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820728/imgs/mobile_b.jpg)核对侧阶与正面大阶的关系，不凭远处绿牌填字或推断门后营业空间。
- 平台上方的 [008/l](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820727/imgs/mobile_l.jpg) 和 [008/f](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820727/imgs/mobile_f.jpg)（同一站 6664910）显示两端的通行口和局部金属短栏。由此保留原主入口位置，将原来挡住侧向通行的两道封闭端头收回。
- 每边按既有平台高差拟合 10 级、休息台、8 级。级数、尺寸、立柱及竖栅间距、窗洞内口、石材色值是模型估计；没有测绘或逐级实测。模糊小字、广告、设备、室内、栏杆端部和圆角过渡未逐件复刻。北面、两侧北半段与屋顶范围不变。

## 可逆与复现

新增 62 个可编辑封闭网格，共 2,276 个原始面。原“大阶翼墙”和“石栏压顶”各加一个形态键 `B016 · 南平台侧向通行口`，只收回两对象的南端，不修改原始 Basis 顶点。隐藏本批集合且将这两个键值恢复为 0 即可与前版比较；如仅隐藏新集合，旧翼墙仍处在开口状态。

四批脚本在同一目录，总装依次调用 `apply_library_east(scene)`、`apply_library_west(scene)`、`apply_library_returns(scene)`、`apply_library_terrace(scene)`。也可以在已装前三批的整景上运行：

```sh
blender -b SOUTH.blend -t 2 --python-exit-code 3 -P refine_library_terrace.py -- TERRACE.blend
blender -b TERRACE.blend -t 2 --python-exit-code 3 -P check_library_terrace.py
blender -b TERRACE.blend -t 2 --python-exit-code 3 -P check_library_returns.py
blender -b TERRACE.blend -t 2 --python-exit-code 3 -P check_library_west.py
blender -b TERRACE.blend -t 2 --python-exit-code 3 -P render_library_terrace.py -- OUT_DIR 17 960
```

重开检查 62 个网格的可见性、法向、闭合与范围，核查原翼墙、压顶的 Basis 和形态键。每侧三条步行采样线逐级验证地面、下段、中间平台、上段、顶层衔接与原平台通道；再检查扶手、压沿、门、窗、竖栅和栅缝，共 180 条射线。预览脚本只在内存中调整机位和日照。
