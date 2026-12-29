# 体育馆 B005 北厅门外的灰石前场

校方[学院路全景 111/6664807 f](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820830/imgs/mobile_f.jpg) 可辨体育馆北厅深石门架、两梯外连续铺面、方形灰石砖缝、浅石缘和沥青道路。112/6664806 [f](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820831/imgs/mobile_f.jpg)、[l](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820831/imgs/mobile_l.jpg) 仅佐证同建筑东侧灰石铺面，不能当作北厅前场范围证明。本次保留现有 B005 北厅暗门、石架、两层台阶和摇篮路原路缘；不新增照片临时锥桶、停车、安防设备，不推定遮挡处树数与停车区范围。

正式 996cdb6f 模型实读：B005 北厅石材外框 x−43.187～−21.318、台阶边 y≈105.79，既有“体育馆侧沥青外步道”在 x−35 的内缘 y110.077、x−25 的内缘 y110.320，顶面 z0.106m；因此在门厅与原窄步道之间添加一个连续低实体，范围 x−42～−22，保守止于照片能够对到北厅黑石框的部分，未推及体育馆西端及东院。0.26m砖距、6mm名义缝以及填接高程是视觉与现有模型估配，不是测绘。原1062顶点步道不改几何，只在此20m区间将表面换作同一可编辑方砖程序材质，拼接不造碎砖实体。门前新台面采用一个封闭可编辑mesh、原步道保留真实外沿不加薄片。旧路和栏、入口台阶和主体均不更动。

总装调用 `refine_gym_north_apron111.apply(scene)`，检查 `check(scene)` 返回一件连续封闭实体和原步道顶点、局部材色限制。执行环境断开，候选代码通过 GitHub 保存；本地 Blender 生成和实际渲染尚未执行，由正式构建检查。
