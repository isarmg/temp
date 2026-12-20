# 摇篮路口西北角 · 摇篮石

[学校的校园景观说明](https://www.cugb.edu.cn/xynews/43236.jhtml)记载，摇篮路与中北路交汇处的题刻为“摇篮”。具体位于路口西北角树下草带，朝向路口，不是金石坪的甲玛矿石标本。按三处校方全景机位交叉定位：

- [085/f](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820804/imgs/mobile_f.jpg)，SHA-256 `33e0d32e99359729ee405d077e1b579510813ce4dd6d34fb93c0cfbc300b14c2`：两组过街白线、草带弧线和红砖楼共同确定街角；可见灰色尖圆顶及朱红竖字。
- [086/f](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820805/imgs/mobile_f.jpg) 与 [086/l](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820805/imgs/mobile_l.jpg) 为同机位互补，分别 SHA-256 `236387392ec6406d1efc39749cdb9c2a9cb3a0d45d2569f5aea7ca443c24c592`、`129b6e696d0d32fa49b50200762b0ee0eeeab8a060b3f1c1e6f1606d73b2e930`：确定字面朝向及体量，确认它在植被边界内，不是路面挡石。
- [087/r](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820806/imgs/mobile_r.jpg)，SHA-256 `e8f8eac48c362436a12063658f58d12c93334e796f6e041496a4984781ff89cb`：从另一侧跨街确认石与红墙转角、步道弧边和斑马线的相对位置。

以 085/f 七条可辨白条近远端与现有斑马线白条相拟合；相邻两个条序最优误差约 5 像素但可平移约 1 米，故**位置为近似**。在该范围内以现有草面、树干和路口净空修正落点。高度约 2.4 米、外形作照片估形、石材为程序纹理，字是可编辑的替代字体，不描摹原书法，也不加未核实的小题跋和活动摆件。原斑马线、道路、草地、树及楼栋保持原样。校方照片不随模型分发。

单独验收：
```sh
blender -b cugb-campus-integrated.blend -t 4 --python-exit-code 7 \
  -P refine_yaolan_stone.py -- verify
```
预期为一个闭合网格、两个嵌入字体的字、九个地面检查点、与附近可见网格无碰撞。正式流水线随整校校验。
