# B024 学9西北转角楼号与北墙西端局部框架

新查到[校方网上迎新学9楼](https://yingxin.cugb.edu.cn/cugbyx/building_x9.shtml) [b20.png](https://yingxin.cugb.edu.cn/cugbyx/images/b20.png)，实际从图像搜索看到512×512红砖楼体转角、浅灰竖柱和平檐、蓝白9号牌。新图与已发布全景[114/l](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820833/imgs/mobile_l.jpg) 交叉确认：学15楼在左，学9楼在右，面向西短墙，9牌靠北转角，邻接北长墙可辨灰柱和连续横梁局部。114/l 实取2500²原图 SHA256 `151fe056fef385b9716b85ae4006be790e93b3c08810ce799c80054a21a433f2`，局部放大确认深色9；蓝色牌面按官网楼名“学9楼”用可编辑几何简化字形估配，不声称从照片读出了全部小字。另[113/b](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820832/imgs/mobile_b.jpg) 为西侧通道的邻机位，SHA256 `40ed2d6ba4ae96c2fbfa79b9ad82cc5e3ff7953303eb728e1760b9153c1613ef`。

从 5b69848 正式模型读取真实 B024 根西北角(50.608,144.977)、东北角(111.239,146.705)、西南角(51.050,129.634)。只为照片中明显可见的北长墙西头灰框短段及与原西墙框柱相连的回角（原模型坐标估配≤6.58m）和西短墙楼牌建5件可编辑实体，不补看不清的北窗、整面北墙或新楼门，不改变已核旧西面、南面、东端、树和道路。牌面位置/尺寸及框架局部高度为图像估配，非测绘。

接入：`refine_dorm9_north_corner.apply(scene)` / `check(scene)`，应在原学9西端组件之后执行。

Blender 4.3.2 已从正式 release 追加真实B024根和原西端组件，实际 apply/check 通过5件封闭正体积网格、全部新增网格挂原根、根顶点原样、北灰框区限于6.58m、9字可编辑。局部 .blend 和真实工作台渲染已完成。尚未执行整校园构建，待集成。
