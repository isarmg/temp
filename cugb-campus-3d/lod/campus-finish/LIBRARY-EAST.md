# B016 图书馆：从东南角至玻璃转角

本批只重建东面的南半段，不把整栋楼计为完成。沿用档案号 B016、OSM 轮廓 `w244249227` 和估算高度 15.2 m。东南翼的深褐花岗岩基座、象牙白石板、单列窄窗和成对窄窗、侧门上方四道独立半圆窗罩、双扇玻璃门与弧雨棚、石阶和邻接蓝绿玻璃转角均为可编辑网格。转角是可见玻璃段，不代表里面楼梯的形状。未移动道路、树木、建筑主体或南门字牌，未使用全景照片作贴图。

## 逐面核对

| 部位 | 现场线索与旧版 | 本批与未解处 |
|---|---|---|
| 东 | [010/b（6664908）](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820729/imgs/mobile_b.jpg) 可见完整东南角至侧门的开窗次序及腰线；[011/f（6664907）](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820730/imgs/mobile_f.jpg) 确认挑檐底板、门把手、石阶、弧雨棚及玻璃转角；[012/r（6664906）](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820731/imgs/mobile_r.jpg) 正斜视复核上下对位。旧版是 14 列 × 4 行等距窗。 | 南半段 7 列旧窗改为 16 樘上部窗、3 樘下部窗、侧门及转角。011/f 右后方邻玻璃转角的首层凹入口及小挑檐后续另见[东侧凹入口](LIBRARY-EAST-ENTRY.md)，其范围内替换两处首层示意窗；东北半段其余 26 樘仍是示意窗，未按本段模板推定后翼。 |
| 南 | [007/b](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820726/imgs/mobile_b.jpg)、[008/b](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820727/imgs/mobile_b.jpg)、[校方正面照片](https://www.cugb.edu.cn/u/cms/www/202008/18092208j4u7.png)。旧版已有弧额、金属馆名、玻璃中厅、双段阶梯和周年图案。 | 全部保留。010/b、004/f 可见深色基座转折、侧台和侧向短梯，旧版下层两翼与实景仍有差别。正面花坛与周年彩绘是不同布置期，不宜直接叠加。 |
| 西 | [003/r](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820722/imgs/mobile_r.jpg) 可见弧窗罩与突出的窄格栅；[004/l](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820723/imgs/mobile_l.jpg) 可见西南角基座与窗；[004/f](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820723/imgs/mobile_f.jpg) 可见南门西侧短梯。 | 56 樘旧示意窗原样保留；西面格栅不能直接镜像东翼。树木和车辆遮挡区仍需独立核对。 |
| 北 | [002/b](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820721/imgs/mobile_b.jpg) 主要拍到西北角的竖向石肋及北面一部分方窗，街树遮挡，下部不完整。 | 保留 20 列 × 4 行的北面示意窗，不能据转角推定整排竖肋、完整洞口或院落进深。 |
| 屋面 | 近景能确认侧边收口，不能俯见屋顶中央。 | 仅随东南翼补压顶及转角收口。原主体平顶未动，天井、设备、机房和排水布局均未核实。 |
| 入口与接地 | 011/f、012/r 可核对东侧双门、挑棚形态和两侧石栏。 | 本批新建门槛、三道外露踏面、平台及石栏。步数、尺度均为估算，地表至平台按四个高差拟合；门上蓝牌文字无法可靠辨认，未杜撰。 |

[校方全景入口](https://www.cugb.edu.cn/pano/qjxy/b/) 中 010、011、012 是不同拍摄站位，不是把同张图的三个裁剪当作三次观测。[校方楼宇说明](https://www.cugb.edu.cn/xyfg2/39110.jhtml)用于身份核对。图中四道上部窗罩是立面节奏，不据此更改建筑档案层数。尺寸、材料、玻璃分格、曲率和开间均为视觉估计，并非测绘数据。

## 复现、检查

在 `facade_landmarks.apply_facades` 之后调用 `from refine_library_east import apply_library_east; apply_library_east(scene)`。现有脚本包含原楼体身份、朝向和高度检查。另可单独执行，输出到新文件：

```sh
blender -b INPUT.blend -t 2 --python-exit-code 3 -P refine_library_east.py -- OUTPUT.blend
blender -b OUTPUT.blend -t 2 --python-exit-code 3 -P check_library_east.py
blender -b OUTPUT.blend -t 2 --python-exit-code 3 -P render_library_east.py -- OUT_DIR 24 1080
```

- 新建集合「B016 · 图书馆 | 东南翼与侧门」；51 个独立网格对象共 4,856 个基础面。所有对象都挂到原楼体。六个旧侧墙批次通过顶点组和遮罩修改器只隐藏东南段；若要恢复示意版，隐藏新集合并关闭这六个「东南翼 · 保留原窗其余各组」修改器。重复载入不会叠加。
- 验证脚本核对原窗保留范围、旧南门关键对象、封闭性、体积与边界；重开后实测 47 条射线，其中窗 19、窗罩 4、门与雨棚 5、转角 2、石墙 2、门前平台与踏面 12、地面 3。检验针对网格，不代表现场尺寸已测准。
- 预览脚本只在当前进程改变日照和相机，不会保存运镜、覆盖主场景或隐藏其他几何。进入编辑模式可以逐块修改；开间与窗罩位置可在 `APERTURES` 和 `ROWS` 调整后从上游场景重建。
