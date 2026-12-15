# B016 图书馆：西南翼、金属竖屏和侧门

东南翼完成之后的独立一批。以 OSM `w244249227` 的 B016 楼体为父对象；只替换西墙靠南的七列旧示意窗。**两侧分别核图**，西侧新增东面没有的高竖屏，未照抄东门的双扇分线、拉手或玻璃细带。

## 证据与范围

- [003/r（6664915）](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820722/imgs/mobile_r.jpg) 从西北向东南看，树后能辨蓝绿色转角玻璃、褐石基座、门洞和深色弧雨棚；门上是四道逐层外挑的浅石半圆窗罩。再向南能辨成对的窄窗、一列明显高出屋面的小截金属构件及间隙。
- [004/l（6664914）](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820723/imgs/mobile_l.jpg) 从西南侧反向看，是南角单窗、窄竖向格片、低层成对窄窗与花岗岩腰线的第二个观察站。可见竖屏与窗口并非同一平面，故建为独立前格、侧缝、横档和顶框，不推测里面的设备或用途。
- [004/f](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820723/imgs/mobile_f.jpg) 与 [005/l](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820724/imgs/mobile_l.jpg) 用于定位西南角与南门。**004/f 的户外短梯是南平台的西侧接入，不是 003/r 的西墙小门**，本批没有将两者合并。
- 进深、柱距、分缝、竖屏尺寸及格片数为模型近似。西侧小门下部被车遮挡，仅拟合素色暗口、雨棚和矮石台阶；不推定开门方向、扇数或牌匾文字。保留北面、两侧北半段、南面入口中厅及主台阶，未处理屋面中央。上一批逐面账单见 [LIBRARY-EAST.md](LIBRARY-EAST.md)，其中西侧 56 扇原示意窗的记录指西侧施工前状态；本批后仅西北的 28 扇原示意窗可见。

## 复现及核验

`refine_library_west.py` 与 `refine_library_east.py` 置于同一目录。标准总装顺序为 `apply_library_east(scene)` 后 `apply_library_west(scene)`。可单独在已装东翼的总场景运行：

```sh
blender -b EAST.blend -t 2 --python-exit-code 3 -P refine_library_west.py -- BOTH.blend
blender -b BOTH.blend -t 2 --python-exit-code 3 -P check_library_west.py
blender -b BOTH.blend -t 2 --python-exit-code 3 -P render_library_west.py -- OUT_DIR 24 1080
```

西南翼 49 个可编辑网格、4,941 个原始面。旧窗的第二层遮罩只作用于原批次的西南 28 个完整窗组，排在东南遮罩之后、原倒角之前。关闭这一层并隐藏西南翼集合即可比较旧版。西面单独生成有方向的顶点顺序，未使用负缩放。

重开检查两侧的遮罩次序和可见范围、材料、法向与封闭性。西侧 85 条射线覆盖 19 樘窗、4 道窗罩、16 格片和 15 空隙、两侧共 12 根边格、门洞及挑棚、玻璃角、台阶、平台、地面；另跑东侧 47 条回归射线。预览仅在内存调整机位和太阳方向，不改写交付场景。
