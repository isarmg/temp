# 淼园西口065：红字题石及左右两地灯

[校园建设处2022年淼园竣工图文](https://xyjs.cugb.edu.cn/c/2022-11-03/766573.shtml)中的[揭牌正面原照212400](https://xyjs.cugb.edu.cn/upload/resources/image/2022/11/03/212400.jpg)可读清低矮浅灰黄石面的红色“淼 园”二字、正面流纹与左右各一黑色地灯。该石不是065/l所示另一无字直立黄褐石，也不是069花坛中的尖峰景石。两相邻全景面[065/f](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820784/imgs/mobile_f.jpg)与[065/r](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820784/imgs/mobile_r.jpg)拼接可见同一题石的相对方位与两个红字，背景为教2北墙、浅灰砖园路、车位与综合教学楼。此处来源明确为2022年11月3日校方发布，2023全景继续可见文字、石面与地灯。

在正式5b69848fc038的实际Blender文件中读过目标区(355–380,230–258)及全部“题石/淼园/景石”对象名称，未找到该题石实体；历史说明中“原题石保留”只是范围说明。新增独立对象，不覆盖两次淼园平台、原折廊、树和道路。

定位沿已核065站与同一地平面投影，从立方体接缝两侧可见石脚拟定局部(4.05,3.78)，轴向沿近侧园路斜边，红字面朝入口机位。以正照石宽高比例和临近人员视觉比例拟定石宽约2.35m、名义高0.94m、厚约0.67m；非测量值。字形按正照局部1000×520缩略图人工描摹可辨中心线与宽度，网格笔划贴合石面斜平面，逐字独立可编辑，不新增中文字体或用生成的错字。石纹采用程序纹理。两黑灰地灯含落地支架、筒身与朝石面的透镜材质，只作可见外形，不补线管、控制器或照度测量。

原图 SHA256：
- 212400 `57aed212db6bc874fafbbde87fcf9c31911a30962fdad5a323afbfa36273ffaf`
- 065/f `0cd08824ee78e7eacb454f66e78a84f64828ac6cc0b0fc05db6363d41b41da75`
- 065/r `f7b7d8c8fc9736dd590e61d87dc84ce4f041ea3f637fb92ad732a20be4cc4cf6`

集成在 `apply_miaoyuan_west065(scene,data)` 后调用 `apply_miaoyuan_sign065(scene,data)`，验证 `check_miaoyuan_sign065(exterior,active_layers)`。所有对象均为独立可编辑几何，无外部照片贴图。
