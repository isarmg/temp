# 东门南绿岛信息栏

本批按校方全景新增一座深蓝框、浅色板面的独立信息栏。位于东门南侧绿岛内，中段球形灌木后方，北侧面向内庭，前面有既有观赏石，未移动树、草、路、门柱、字牌或两块景石。

## 证据与界限
- 校方全景 061/r：<https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820780/imgs/mobile_r.jpg>。原片局部明确可见蓝灰突出折檐、深蓝窄框与浅色展板；左下部分受灌木遮挡、右侧近树干。
- 校方 060/b <https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820779/imgs/mobile_b.jpg> 和 061/b <https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820780/imgs/mobile_b.jpg> 确认南岛、绿地边缘、树列和两块景石相对位置；栏体处受灌木和视角遮挡。连续场景是定位参考，并非栏体细节的独立测绘。
- 绝对坐标约 (496.4,-13.4) m，顶盖约2.04 m宽、总高2.10 m、帽檐深0.48 m，柱脚落原草地标高0.163。量均为视觉估配；双柱、脚座为实际构造合理推定，非照片直接可完整辨认。
- 不复制模糊地图/字牌/徽标，浅色内板保持无字可更换。未使用照片纹理。

## 模型
8个独立可编辑网格：双脚座、双立柱、箱体、银灰嵌框、浅灰白展板和薄板折面帽檐。金属与背板用独立非照片材质，外观有微倒角。原绿地轮廓与既有模型均不更改。

入口：`apply_east_gate_info_cabinet(scene,parent)` 放在上一批石景模块之后。验收函数 `check_east_gate_info_cabinet(scene)` 检查零件数、柱脚接地、总宽高和无字板面。
