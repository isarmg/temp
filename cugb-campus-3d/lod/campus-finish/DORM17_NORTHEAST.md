# 学17楼东北折角｜B021 / w299166889

这是一份可在西墙版前后单独应用的 `i0–3` 替换模块。校方[学17楼建筑说明](https://www.cugb.edu.cn/xyfg2/39116.jhtml)区分了东北、北和西南三个出入口。这里重建的是学17东北折角，绝不是路边石牌楼或中北门。

## 照片与保留范围

- 校方 [088 左面](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820807/imgs/mobile_l.jpg) 前景见灰石隔柱、左侧固定大玻璃与右侧玻璃门、淡灰实墙中的窄窗、右侧银灰水平肋玻璃条、两块米白细竖格栅及长灰石隔带，可作为立面细节依据。车辆遮了门前低区，原广场及入口台面保留，不补造车道、台阶或栏杆。
- 校方 [089 正面](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820808/imgs/mobile_f.jpg) 由校门外定位东北退台，同时可见两岸北墙、暖赭回墙和高处第二格栅带。[088 上面](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820807/imgs/mobile_u.jpg)与[090 上面](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820809/imgs/mobile_u.jpg)辅助确认邻接体量。格栅的高度、层号与立面尺寸为照片视觉估算，不作实测。
- 校官网[2023年走访](https://www.cugb.edu.cn/bdkx/43900.jhtml)的学17照片仅有室内/门厅，未拿来推断遮挡立面。远景小牌未判读，不加猜写文字。
- 原 B021 主体网格、所有其他已存在对象及其可见性保留；唯一既有对象变化是原门窗网格新增只针对 i0–3 的可逆遮罩。西长墙、南长墙、北门/东墙、体量屋面、周边道路、树木、校门与室内均保留。

## 重建及检查

`blender -b 基线.blend --python-exit-code 4 --python refine_dorm17_northeast.py -- ../conference-east/scope-layers.json.gz 东北折角测试.blend`

`blender -b --python-exit-code 4 --python check_dorm17_northeast.py -- 基线.blend 东北折角测试.blend ../conference-east/scope-layers.json.gz ./东北折角检查`

在总装 `apply_dorm17_east` 后调用 `apply_dorm17_northeast(scene,parent,data)`。集成校验 `check_dorm17_northeast(exterior,layers)`；独立校验重开前后两份全量场景并对比旧对象和顶点组。
