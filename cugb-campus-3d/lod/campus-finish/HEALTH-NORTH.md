# 校医院 B031：北墙红砖翼的实景窗柱

本批为 `w436059505` 同一栋校医院补北墙。原东端玻璃、三组活字、南立面、屋檐高度、局部地坪均不动，学18独立保留。北向砖墙从与东玻璃相接处起，做到当前轮廓内仍能核清的西段；照片中更远的西梢不锁轴、不拉长体量、不把它当成已完成。无新增道路、邻楼、入口、牌匾或室内。

## 图证

- [学校官方全景校园](https://www.cugb.edu.cn/qjxy.jhtml) 学18南门场景 `10221973` 同一站：[f](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/69255117/imgs/mobile_f.jpg)、[r](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/69255117/imgs/mobile_r.jpg)、[b](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/69255117/imgs/mobile_b.jpg)、[l](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/69255117/imgs/mobile_l.jpg)。转向东可追到红砖与玻璃收口，反向可见旧翼向西延续及遮挡；是同一摄位不同方向，不当作两次独立测量。
- [校医院官照](https://bm.cugb.edu.cn/xyynew/upload/resources/image/2021/10/11/172666.jpg)仅互证同一东玻璃及砖翼檐口颜色，是东南面；不拿它推北墙窗数。
- 按同一摄位的横檐和东端旧收口作透视整流，三层窗、宽窄不均的灰壁柱、中间灰石横带、灰绿檐边、部分网罩、室外机和两道辨得清的落水管可定位。仅建读得出的 37 个窗龛，树枝挡住的两处上排保持原砖墙，不补玻璃和看不清的招贴。视觉拟配范围为模型北边从东端向西约 5.04–43.57 m，不是建筑测绘尺寸。

## 复现和验收

在原校医院模块后调用 `apply_health_north(scene, parent, full_layers)`。原砖体只加两项可以关闭的局部布尔：轻退墙皮与真实浅窗龛。灰柱、窗框、玻璃、室外机和网格是原生 Blender 网格；砖缝按 UV 程序生成，不使用现场照片贴图。窗后挡板仅给外观表现，不复原医疗室内。可见网格在原 OSM 多边形内；机器略内收、不新增占地。关闭本批新组件和布尔即可见旧北墙。

`check_health_north(scene, full_layers)` 核对窗深和旧砖复显、灰柱接原勒脚、机器和其它网格在原边界内、未做北区段落、东/南/西、屋面及基座射线不变；原 `check_health_center` 的门牌、东玻璃、南砖和地坪检查仍独立运行。
