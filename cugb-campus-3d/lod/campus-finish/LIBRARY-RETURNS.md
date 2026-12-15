# B016 图书馆：南翼首层石基与东、西转角

本批接续[东南翼](LIBRARY-EAST.md)和[西南翼](LIBRARY-WEST.md)。沿南向两翼各八开间配合**原有窗洞**补褐石基座，衔接两侧原有窗间墙和腰线。不改原窗、主平台、大阶、字墙或中厅玻璃；树、道路与机位也不写入变更。整批挂在 `B016`（`w244249227`）下的独立集合，隐藏该集合即可对照。

## 依据与边界

- [010/b，6664908](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820729/imgs/mobile_b.jpg) 能看到褐色首层、深色压边与窗口内返从东端转向南侧。 [007/b，6664911](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820726/imgs/mobile_b.jpg) 核定中间入口和两翼的相对关系。
- [004/f，6664914](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820723/imgs/mobile_f.jpg)、[004/l](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820723/imgs/mobile_l.jpg) 与 [005/l，6664913](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820724/imgs/mobile_l.jpg) 交叉定位西南转角、深色首层和前方平台。平台侧壁的接入门、短梯和下部窗与建筑东西墙小门不在同一位置，**本批不补画这些构件**。
- 石材分板、出墙深度、压边与接脚为近似。按既有开间排布，不代表实测窗数。北立面、东西两侧北半段及屋面中央仍未据此认定完工。

## 复现与验收

将 `refine_library_east.py`、`refine_library_west.py` 和本批脚本放在同一目录。总装依次调用 `apply_library_east(scene)`、`apply_library_west(scene)`、`apply_library_returns(scene)`。也可在已装东、西两翼的整景上单独运行：

```sh
blender -b BOTH.blend -t 2 --python-exit-code 3 -P refine_library_returns.py -- SOUTH.blend
blender -b SOUTH.blend -t 2 --python-exit-code 3 -P check_library_returns.py
blender -b SOUTH.blend -t 2 --python-exit-code 3 -P check_library_west.py
blender -b SOUTH.blend -t 2 --python-exit-code 3 -P render_library_returns.py -- OUT_DIR 18 980
```

本批新增 20 个可编辑网格、960 个原始面，未替换原对象或原材质。重开检查父级、封闭与法向、净空范围及踢脚接地；112 条射线覆盖南面两端玻璃、窗楣、窗下板、窗间墙、踢脚、腰线，以及与侧墙的两道转角接缝。另用 `check_library_west.py` 回归东、西翼。预览只在内存中调整机位和太阳方向。
