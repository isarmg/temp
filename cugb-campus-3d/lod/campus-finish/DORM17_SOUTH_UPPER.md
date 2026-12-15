# 学17楼 B021 南长墙上部

保留底层是本次范围，不代表底层已验收。094 上、096 右、097 左皆为校方全景，三处同时识别同一个西南灰折角，进而把灰角以东凸窗列定位到原 i5 南墙，而不与 092/093 的西墙混淆。

- [097 左面](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820816/imgs/mobile_l.jpg)：右上纵列见六柱封窗、米灰浅窗裙线，与旧模型九等分不符。靠灰核心留暖赭实墙收边。右下为近景杨柳树及低屋，不可用来推断楼身底层。
- [096 右面](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820815/imgs/mobile_r.jpg) 与 [094 上面](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820813/imgs/mobile_u.jpg)：近远对照凸窗浅底、蓝灰窗带、金属百叶及窄退槽。
- 保留原南墙首层所有对象、整个 B021 足迹及屋面、各东北及西南折面、已完成的其他墙、道路及植物。只可逆隐藏旧南墙上段的对象。各窗排及色值为相片视觉估值，不声称门、首层、树后及内侧完成。

总装调用 `apply_dorm17_south_upper(scene,parent,data)`，可独立应用，不调用西墙或东北模块；集成校验调用 `check_dorm17_south_upper(exterior,layers)`。

```sh
blender -b 基线.blend --python-exit-code 4 --python refine_dorm17_south_upper.py -- ../conference-east/scope-layers.json.gz 南墙测试.blend
blender -b --python-exit-code 4 --python check_dorm17_south_upper.py -- 基线.blend 南墙测试.blend ../conference-east/scope-layers.json.gz ./南墙检视
```
