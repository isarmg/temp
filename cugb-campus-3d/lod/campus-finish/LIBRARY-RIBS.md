# B016 图书馆：西北转角往南的五道石肋

**西面宽板不排窗，能辨认的窄窗在肋的北向短折面上。** 这里不是[西南翼](LIBRARY-WEST.md)的金属竖屏，也不同于[北墙西段](LIBRARY-NORTH.md)的横向三加二窗组。只在既有图书馆 `w244249227` 西侧上段增加可编辑集合，原北墙、首层、南翼、侧阶、屋面、树木、道路均不改。

### 校方影像与取点

- [002/b](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820721/imgs/mobile_b.jpg) 和 [002/u](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820721/imgs/mobile_u.jpg) 是**同一站 6664916** 的后、顶两个面。上沿连续出现五个向西挑出的前角。第一肋窗楣向右上斜，与西面宽石板的上沿斜向相反，吻合北向返边；第二、三肋只露出依次变窄的一段。能辨认上面四排的局部和第二肋下部一个暗口。轴 1、3 的底部及末两肋的折面有树冠、前肋遮挡，不推定藏有几排窗。
- [001/f](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820720/imgs/mobile_f.jpg) 与 [001/r](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820720/imgs/mobile_r.jpg) 同属另一站 6664917；可辨南端竖肋结束，接深色窄开口和另一个浅色转角，不能顺势复制第六道。
- [003/f](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820722/imgs/mobile_f.jpg) 与 [003/r](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820722/imgs/mobile_r.jpg)（6664915）沿西墙反看，树后可见高出深色首层的石面、折回处与玻璃转角。这里主要确定范围，不能从 003 单独读出五肋数量或折面窗格。本批不处理后续回折、门、踏步、金属格片与低层开窗。

将 002/u 衔接到 002/b 上方，取原图边长 2500 px，向上的扩展区 y 为负；换算方式同[北墙核对](LIBRARY-NORTH.md)。下面为西向宽板顶沿两端的人工拾取值，不是现场尺寸：

| 肋号（北至南） | 靠北端 x,y | 靠南端 x,y |
|---|---:|---:|
| 1 | 1617, −609 | 1784, −430 |
| 2 | 1859, −340 | 1980, −204 |
| 3 | 2039, −140 | 2130, −38 |
| 4 | 2174, 12 | 2248, 94 |
| 5 | 2283, 134 | 2342, 200 |

沿用原楼 15.2 m **估高**，从上沿与转角的透视关系近似拟合：首根距西北角 2.265 m、节距 2.846 m、宽面 1.864 m、较肋间墙面挑出 0.873 m。模型数值仅为复现，**不具毫米级精度**。取可辨的窄窗轴做 12 樘窗，第二肋另保留一个不分格的暗口。玻璃色、横档、板缝、深度和标高是近似；看不清的折面以素板示意，不能据此判定现场是实墙。主体矩形轮廓内的进退、屋面高差与设备未测量，不在本批改动。

### 复现和验证

集合「B016 · 图书馆 | 西北角五道石肋」内有 5 个独立石肋对象、12 樘分格窗、1 个暗口及 1 个角墙与肋间石面，共 19 个可编辑网格、6,990 个基础面。取西北角为基准，`d` 朝西、`s` 朝南，可修改 `STARTS`、`WIDTH`、`RISE`、`SLOTS` 和 `COUNTS` 重建。西北侧原来 28 樘示意窗中，12 樘上部窗位于新墙背后，另 16 樘在本段之外，均不更改原始网格或遮罩。原窗台最多挑出约 0.445 m，新墙连续背板出至 0.460 m。隐藏新集合即可还原。

在已有五批图书馆脚本后调用 `apply_library_ribs(scene)`，再次调用不会叠加。将脚本与其他图书馆脚本放同一目录，源照片不参与构建。独立使用时指定尚不存在的输出文件：

```sh
blender -b NORTH.blend -t 2 --python-exit-code 3 -P refine_library_ribs.py -- RIBS.blend
blender -b RIBS.blend -t 2 --python-exit-code 3 -P check_library_ribs.py
blender -b RIBS.blend -t 2 --python-exit-code 3 -P check_library_north.py
blender -b RIBS.blend -t 2 --python-exit-code 3 -P check_library_west.py
blender -b RIBS.blend -t 2 --python-exit-code 3 -P render_library_ribs.py -- OUT_DIR 40 608
```

专项核对边界、封闭、法向、接合、旧侧窗修改器及 173 条射线：西面宽板 60、肋间墙面 15、短折面 5、北向窄窗及暗口 65、被覆盖与外露的旧窗 28。预览只在内存中更改临时光照和相机。
