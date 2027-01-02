# B018 综合办公楼短内折实景补全

校方全景两个独立站点各两个相邻立方体面重叠视野证明，朝北的12.6605m短折返面并非原模型的一组宽窗轴与全封闭勒脚，而是六层四组深窗、首层三组白框窗及一樘蓝灰双门。057/r显示前三轴及双门，057/b继续显示第四轴和最外首层白框窗；058/f与058/r对应复现两个区段。之前仅使用057/r及058/f时，双门后墙被视角裁切，误认为三轴。本次替换三轴候选，恢复完整四轴。原有长内院墙、邻接门雨棚、屋面、地面保持。仅对21个旧短墙网格增加可逆遮罩，不修改原始网格顶点或材质。新40个独立可编辑封闭网格，沿原建筑两角点定位；视觉比例估算，不是测绘尺寸，不推断用途或室内构造。

- [057/r](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820776/imgs/mobile_r.jpg) SHA256 da9cab5f5258f64814b87d6c8549d83a634a2649c1d5ad829fa33dfcbb90ca45
- [058/f](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820777/imgs/mobile_f.jpg) SHA256 036479028dd38751d8433d13f9c3b22b468eb6f1ddb81fd890549b31d87202ad

- [057/b](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820776/imgs/mobile_b.jpg) SHA256 7ef10c0a1455990cbcb219c205f178f341f2ddfa61e6ff66f9f0a22dce637bd4
- [058/r](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820777/imgs/mobile_r.jpg) SHA256 57bc5993695fa77393e4098faf0a13fa92420123dcc3a47be7aca76d3d17fd8a

实际 Blender 4.3.2，从 official15（SHA256 5b4c9e581eef955a3cc7a785e6095d2de062c0085105476564049c3a55d8f5d4）选择原物件并另存候选模型，第二独立进程冷重开一致。24组真实凹口、288玻璃和60面板场景射线、66底层门窗场景射线（其中42次直接命中玻璃）全部通过；361个既存网格原始签名保持，旧东102、南48、长内院72窗轴件及92雨棚顶点、170屋面顶面探针、24场景屋面探针和14屋面周边探针保持。候选 SHA256 7204af83fca0632ff812fd03b287a28ea5672a6f7430bef4083ca69b43ac8dfe。局部真实模型通过，不声称全校园整合或发布成功。
