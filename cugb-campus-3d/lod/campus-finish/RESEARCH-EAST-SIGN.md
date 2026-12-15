# B010 · 科研楼南墙东柱蓝牌

[校园全景 072/6664846 的 b 面](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820791/imgs/mobile_b.jpg)显示在楼的南面东侧分块石柱上，右邻窄窗的蓝白牌。可见「科研楼」后缀，左端部分被近处低墙遮挡；「综合科研楼」完整称谓由 [073/6664845 全景场景](https://www.cugb.edu.cn/pano/qjxy/b/) 热点与[校方平面图](https://www.cugb.edu.cn/pano/qjxy/b/assets/60ajkOumea7/image/38117b200893ff3db6966390bc5f11cav5.jpg)补全。右端圆角和浅色徽位可辨；徽采用[学校现行盾形标识素材](https://bm.cugb.edu.cn/vis/c/2017/05/22/493361.shtml)的反白样式填充，**不宣称原照片能读清徽中微字**。蓝下排过细不补猜。字体为黑体的可读近似，并不是原字库。

- 原衬板和三组西牌网格保持原样；仅从共有网格拆除既有东蓝前板与东字，再在原位置装新蓝圆角、可编辑中文标名及右侧徽位。没有添加第三块牌，也不改朝东返墙、门、足迹或环境。
- 总装在科研楼原精修后运行 apply_research_east_sign(scene,data,asset_dir=None)；重开后调用 check_research_east_sign(scene,data) 对西侧三组（衬板、蓝底、字）执行世界坐标与多边形摘要对比，核东侧原衬板未改、仅一块可见新东牌及朝南的可编辑中文字，并做正面可见性探针。
- B010ResearchPlacardSans.otf 为 Noto Sans CJK SC Bold 的五字子集，字体以独立名称保存、OFL 许可见 [OFL-EastCampusPlacards.txt](OFL-EastCampusPlacards.txt)。可用原工程 prepare_sign_fonts.make(source,dest,"综合科研楼","Research South Placard Sans") 从 NotoSansCJK-Bold.ttc 的 SC 面制备。
