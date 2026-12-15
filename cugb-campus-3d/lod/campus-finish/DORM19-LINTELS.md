## 学19楼架空口过梁的局部收边

[西向 076 l](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820795/imgs/mobile_l.jpg)及[东向 076 f](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820795/imgs/mobile_f.jpg)可见开口上暖色实墙和相对连续的浅色细线。旧模型开洞时先遮了玻璃及与洞相交的框，窗顶及部分窗侧的边框留成孤立 L 线。本修补用旧玻璃的遮罩与跨度配对，成组隐去其孤立窗框；保留上方完整窗排、柱、开洞、原建筑足迹及材料。过梁浅线的深度、高度与色差只作视觉近似。

先运行 `apply_dorm19_arcades(scene,parent,data)`，再运行 `apply_dorm19_lintels(scene,parent,data)`。原版 v34 上保存再打开的独立测试：西 7 段、东 8 段孤立框消失，两道连续收边共 42 点射线通过，上层 5 块玻璃保留，原 80 根双向通透射线全部通过，22 个场景未变。
