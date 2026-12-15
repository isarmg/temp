# 学17楼 B021 南下段实景细化

本次只改 i5 南立面 1.14–46.19m 的低区，范围及每窗尺度为配准估算。旧连续石墙底、墙脚两端、原南上段、真实街道及已有学17其他模块不动；不新增门、坡道、停车线或护栏。

如直接读全景序号，092/093 容易被认作西侧。正确判断靠相对位置：校方全景 092/093 [左面](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820812/imgs/mobile_l.jpg) 的砖楼以热点“学2楼”匹配 B059 东2楼足迹，旧五层砖楼位于学17正南；故同站 [092 右](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820811/imgs/mobile_r.jpg) 和 [093 右](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820812/imgs/mobile_r.jpg) 对应学17朝南底层。再向西 [094 右](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820813/imgs/mobile_r.jpg) 才看到灰色西南折角。南下段采用原位成排灰石柱、窄高竖窗、棕砖短楣和独立低通风格栅，各物件为可编辑网格。西侧高窗变体取 093 近景，东侧连续短楣取 092 实景。

未拆除任何旧窗网格：只对位于覆盖范围的完整连接岛加可逆遮罩，首层原有所有网格可恢复。原西墙可独立由 095r/095b 和 094r 对照；不把本次南侧图作为西侧的唯一证据。两端遮挡与窗后室内没有测绘。

总装在已有学17细化后另调用 apply_dorm17_south_lower(scene,parent,data)。集成校验 check_dorm17_south_lower(exterior,layers)。独立生成调用 refine_dorm17_south_lower.py（参数：scope_layers.json.gz 与输出 blend），重开对照调用 check_dorm17_south_lower.py（参数：原 blend、新 blend、scope_layers.json.gz、渲染目录）。
