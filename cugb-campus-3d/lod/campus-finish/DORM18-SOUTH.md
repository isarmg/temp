# 学18楼 B013：南口整段低层校正

## 取证与位置

- [校方校园全景](https://www.cugb.edu.cn/pano/qjxy/b/) 中的专设场景「18号楼」10221973：[l 面朝入口](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/69255117/imgs/mobile_l.jpg)、[b 面左肩](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/69255117/imgs/mobile_b.jpg)、[u 面朝檐下与上方](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/69255117/imgs/mobile_u.jpg)。不同方脸来自同一机位，对应处不能算独立拍摄。
- [另一现场照片](https://img.dxsbb.com/upFiles/infoImg/2022082934836825.jpg)（[刊载页](https://www.dxsbb.com/news/16285.html)）从门东侧斜看，复核同样的广幅石阶、右端立管、两个门扇窗组、横竖幕墙梃、带四个方井的挑檐和两侧浅色护栅；不以近景来访者作模型内容。
- 校方 [100 r](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820819/imgs/mobile_r.jpg) 和 [102 b](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820821/imgs/mobile_b.jpg) 在校医院外对照学18南东面与路向，门口受低楼遮挡。专设场景通过 101 的连线位置及相对建筑面定位为南口；[学校后勤](https://hqjt.cugb.edu.cn/c/2023-05-31/780705.shtml)明列南门、西侧闸机，不能混为一处。学校[楼宇档案](https://www.cugb.edu.cn/xyfg2/39117.jhtml)用于核实身份。

只替换原 B013 南边 i1 最低两排。六道可辨踏边、四只真实浅井和圆灯、斜收口暖灰金属侧板、深退幕墙、可编辑两樘双扇门与实见一侧打开的入口，以及其两侧低位护栅窗。门后只留浅视深回墙，不复制看不到的大厅和宿舍内部。安装尺寸来自两端像素及原 43.96 m 线作比例估配，含阶高/栏杆/玻璃格，不宣称现场测绘。照片的蓝色小通知未制字，不补西闸机、室内设施、近处景观或西区道路。保留当前 44.75 m 名义高度、原足迹八点、东立面和南侧上层原模型，楼层数不据效果图推断。

## 复现与验收

在既有 `apply_dorm18(scene,parent,scoped,full)` 后接 `apply_dorm18_south(scene,parent,full)`。此处是 B013 单栋例外，须传未裁切的 `model/campus-layers.json.gz`。挂于新集合的两个可编辑差集分别限定玻璃后浅凹和原南侧低段竖柱；只关闭它们及指定的南墙低位遮罩即可恢复原模型。没有将实体四面一起换肤。

成品以 `check_dorm18_south(scene,full)` 重开检查旧罩不吞上层、幕墙和新柱不越过原立面侧端；可在 v51 用 `--baseline` 同入口试装，不保存整场。验收的是踏边及门后浅凹的真实几何、方井落差、踏阶/栏杆接触点和非目标立面几何不变。

主装配 v51 核验：47 个可见编辑网格加两个局部差集刀体；仅遮 655 个旧南低位块，546 个上部与其他面采样保持。学18属单栋保留例外：入口前无原 OSM 校园地表，其它铺面或底板亦无；三个模型坐标 (-146.906,265.847)、(-140.352,265.971)、(-133.798,266.095)m 向下探到目录外。根据两帧可见的灰色近阶硬铺，只建阶下和前方 0.91m 的局部灰坪承托（9点通过），外围仍裁切，不新增道路或西部地表。预览中另有素色背景，除门口灰坪外不写进总装。
