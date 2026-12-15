# 学17楼 B021 东长墙：校方实景重构

## 依据和范围

* [校方校园全景](https://www.cugb.edu.cn/pano/qjxy/b/) 078 / 6664840：[左面](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820797/imgs/mobile_l.jpg)、[上面](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820797/imgs/mobile_u.jpg)。南侧回望确认南端宽实墙、实墙下段可辨「学17楼」与白底大「17」、细落水管、约四道凸横肋/排、四条窗间退槽、暗石裙墙与暖赭窗下嵌板。用手工点选屋脊/底边与侧角做影像校正，只为比较相对位置，不视作测量。
* 同全景 088 / 6664830：[后面](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820807/imgs/mobile_b.jpg)、[上面](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820807/imgs/mobile_u.jpg)。从北侧反看，核对同一凸窗阵列的五组分布、真实出挑与退槽深浅、北端暗石、部分底层窗和上檐。右侧灰斜体属于原相邻面，不重做。
* [学校学17楼介绍](https://www.cugb.edu.cn/xyfg2/39116.jhtml) 用于核名；原档案 B021/w299166889、东面足迹第 4 边（从原序号零计）及原 49.95 m 名义高度不改。

以 v49 已有的 40.073 m 东边线为范围，仅去掉该边的旧占位窗。南端一窄、其北四宽，带角玻璃、中央整高设备百叶、实心砖裙和浅底阳台板，之间出挑与内退相间。14 排为可对齐的外立面水平窗带，不是实测或登记层数。首层只在两帧照片可辨的区段设置长窗及不通门的窗下嵌板，树后保留不细分的底墙。颜色、深度、间距、落水管和楼牌安装数值均为影像估值。东牌的字按可读内容以原生网格笔画生成，不依赖机器字体；只建浅色小徽轮廓，不复制看不清的徽纹或小字。这是新识别的东牌，已有西南两部件不变。西、南、北、东北折边、屋顶、道路、树木不在此次范围。

## 复现和检查

- 复用原项目模块和原 scope-layers。集成在 `apply_dorm17_north` 后调用 `apply_dorm17_east(scene,parent,layers)`。
- 专项验收 `check_dorm17_east(scene,layers)`，或用 Blender 后台在已构建的场景执行 `check_dorm17_east.py -- scope-layers.json.gz`。对未改的 v49 加 `--baseline`，同一入口即刻试装于内存，不保存整景；用项目原 Python 路径找到同级模块、`lod` 和 `cugb-campus-3d`。
- 试装重读：50 个可编辑网格，140 个旧占位四边面可逆遮罩，恢复后完全匹配原评估网格。覆盖窗、横肋、退槽、设备百叶、首层窗及窗裙、落地基座和东向数字笔划。学17 126 个旧对象指纹、另 11 边 440 个射线观测、旧西南楼牌两网格、北门 4 点/北窗 28 点/台阶 9 点原回归和 46 楼档案编号不变。新网格均不越东墙范围、不超过原楼顶。
- 如需比对未遮罩形态，关闭东墙集合和「隐藏新立面后的示意窗 · 学17东长墙」这一项即可；原西/南和北侧的两项遮罩保持。
