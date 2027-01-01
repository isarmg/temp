# 摇篮路北支西南转角：接续已有导览牌灰砖的人行带

原 [导览牌灰砖](YAOLAN-MAP-SIGN.md) 只做到 X398.15；[北支西侧沥青](YAOLAN-NORTH-BRANCH-WIDEN-2027.md) 已纠正原窄车路，但尚未补实际人行曲缘。此前 [取证笔记](YAOLAN-GARDEN-EVIDENCE-2027.md) 明确保留此处人行砖及三球灯、低石池为待配准。本轮只补明确的共同地表，不在标牌前创造临时物件，不移动任何原树或车道。

## 独立实景和定位

- 校方 [041/b 2500²](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820760/imgs/mobile_b.jpg) 的白灰石边、交错灰砖及草地内边从导览牌近处绕路口接向北；[041/l](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820760/imgs/mobile_l.jpg) 见弧形临车路边、正交砖缝、原树池、独立黄路缘。两面来自同一机位，不能当独立照片。
- 独立东向观察机位 [018/r](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820737/imgs/mobile_r.jpg) 同时出现薄蓝导览牌、两刷白树干、连续弯人行带、三球灯及两级低石池。照片左端连接东西摇篮路、右端延伸至北支沿路，验证不是孤立短坪或草径。[040/l](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820759/imgs/mobile_l.jpg) 复核已有导览牌东端灰砖连续性。041→018、018→041 校方地图热点方位分别约74.92°、260.35°，两侧位置关系与既有模型一致。
- Wayback z19 y198503 x431583/431584 的34007和41468两个版本可见西边浅色铺装带与道路连续，局部树影、原图像素不足以精确判定灯脚及低石池。原照片/影像仅用于判读，不提交图片或当作贴图。原图SHA256依次：
  - 041/b 942b699ea3cc4c969f68c7aa91022c4db6aaeaed9b3619625ead0ca1c17a0e25
  - 041/l 782519dd9db2800d521cad067e3a1035e1e35748976b67460a9c0992843cff89
  - 018/r be7ed5d03ecf7e93881155587fb0aae11bfa7003d50e0bc7034d387caaccf617
  - 040/l 7a06ebb1acdf6f59382451ec65bd42d0f8ddf856f20ee8829321e5a1a0e25288
  - [34007/198503/431583](https://wayback.maptiles.arcgis.com/arcgis/rest/services/world_imagery/wmts/1.0.0/default028mm/mapserver/tile/34007/19/198503/431583) d5c8ad8e1c794e6691ccd395dc923177d6798175db0cf2eb79a53ed602690100；[34007/198503/431584](https://wayback.maptiles.arcgis.com/arcgis/rest/services/world_imagery/wmts/1.0.0/default028mm/mapserver/tile/34007/19/198503/431584) de303b6f896e44bc661b344eecc513a0ccf8275ecf3ba72b199ea2551b511ff6
  - [41468/198503/431583](https://wayback.maptiles.arcgis.com/arcgis/rest/services/world_imagery/wmts/1.0.0/default028mm/mapserver/tile/41468/19/198503/431583) e98ab75c733ab4457f3b613a15b1c7fbef4423ecb24fdb3744eb5db245a819bc；[41468/198503/431584](https://wayback.maptiles.arcgis.com/arcgis/rest/services/world_imagery/wmts/1.0.0/default028mm/mapserver/tile/41468/19/198503/431584) 60fb6f8d7c98c43567df38bfe5de903ed57e36bbbc951ec352ecac8aa7c3cfd1。

## 实体范围及保留边界

真实旧导览牌灰砖东段闭合边 X398.15/Y132.42–135.55、边顶Z=.004；真实旧沥青/第19西侧加宽边在 Y133/135.55/138/145 各为 X401.698/400.898/398.706/397.958。对两原路网格逐面边求交，而非给固定宽度让新物侵占原车面。旧灰砖与新连续面共享 X398.15/Y132.85–135.55；过了转角平滑向西北贴现有沥青西缘，两侧保守宽度估配，直段设计2.15m，其中临路浅石缘0.14m。新增总29.735㎡，建模南北跨度12.55m（不是现场测绘的长度），表面复用旧导览牌灰砖材质，交错砖缝由原程序材质表现，不新增碎瓦或每一块碎砖；闭合薄体底接原−.021m地，沿既有东端坡形由Z=.004平顺衔升至Z=.117；北端收尾仅处理模型边界，并不声称现实存在坡道。未将草地内低石池、三球灯、岩石、树位和再北延伸任意外推，未重复原车道拓宽，未向已排除范围建模。

模块 refine_yaolan_corner_sidewalk.apply(scene) 在既有导览牌和第19 apply_yaolan_north_branch_widen_2027 后执行；check(scene) 为正式保存重开入口。14件真实旧地、树、牌、路网格/矩阵/材质签名逐项保持。实际选择性追加根16全校保存 0be59d8d1b11eddd39ee197d5c79991a33de7afa8d26eda7fc72469d71e78914 及第19完整道路候选 786612917d14b2180e968403b79c79bd76ef9d358064142938fa30688da961d4 中该一真实网格，共220旧对象。1323个前置裸地探点在首次创建前实际首击原校园地表，施工后1323点首击新表面，28旧灰砖两侧共边、156既有道路两侧共边、60外部地表均实际通过；单一闭合正体积3.9847m³。Blender 4.3.2 单独保存后新进程通过同一实际验证，候选 SHA256 7e34ec9c76aa73355f96d59237393a10fb29b8ac78b910889d0591379ba226b3。未宣称整校合成已验，最终根统一重建及原22场景复核。

旧验证的独立复回归也通过：第19原实际面/接缝/外界/北支接驳检查逐项运行原 checker（524、45、18、15），原导览牌3底脚、4树池、18人行、21车道共46条旧实际射线通过。由于独立候选从两个存档追加，旧道路材质原共享同一数据块在夹具被复制；在新冷重开检查已经通过后，仅在该不落盘的旧检查进程恢复原共享材质索引及裁掉的远端真实北横支对象供旧函数原样执行，并未修改实际候选或正式模块。原场景自构建时本来具有这两项关系。此次新模块没有修改或放松旧检查。所有源码按 Blender 上游 Python3.11 语法预检通过。

2027年1月1日云工作盘意外重置。此报告与 Python 模块依据重置前已经完成的原工具调用、实际测试输出及原照片摘要重构，历史候选及测试日志不再可从该云工作盘读取。上述实测均为重置前独立实际执行结果，不是重置后新增的回归或重建。
