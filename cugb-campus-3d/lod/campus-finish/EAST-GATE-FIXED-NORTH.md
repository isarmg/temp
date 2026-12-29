# 学院路东门 · 北弧翼后固定浅灰钢格栅
- 校方全景 [062/f](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820781/imgs/mobile_f.jpg) 和 [062/r](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820781/imgs/mobile_r.jpg)：前面右侧北弧翼的「学、大、质、地、国、中」六块赭红色字牌后有浅灰细密网格，垂直钢线顶端局部高于顶横线；不是可伸缩中门。两面是同一机位。
- 第二独立证据：[N509FZ 2025-03-17 正面实拍](https://commons.wikimedia.org/wiki/File:East_gate_of_CUGB_(20250317113202).jpg) 右翼字牌两侧和上方再次清楚见相同钢格；参考照片不嵌入模型。未将其外推成2026年新围界。
- 模型沿现存北翼七柱对应弧线建立六跨固定浅灰钢格及七根独立钢柱，距原弧线内侧约1.13 m、高约1.50 m、网格竖向间距约0.10 m。照片估配、不是测绘。沿用现有南翼相同钢材，不替换原柱、字牌、中央伸缩门、北侧道路或南弧翼。采用实际三维钢线与开口，不使用贴图。
- 集成入口 `apply_east_gate_fixed_north(scene,parent)`，在南翼组件后调用。基础检查 `check_east_gate_fixed_north(scene)`：六跨透空、七脚座位于原石平台，中央通道未被新物件遮挡。
