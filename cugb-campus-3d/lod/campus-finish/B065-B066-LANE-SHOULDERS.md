# 校史馆B065北—白楼B066南夹巷 · 两侧连续石铺

## 校方原照和定位

- [058/b](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820777/imgs/mobile_b.jpg) 实见B066南墙四竖槽、南门雨檐及东角、白瓷墙前浅暖灰矩形砖硬地，中央旧硬路色调与接缝较不同，井盖和排水格栅位置未可靠登记。
- 独立 [082/l](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820801/imgs/mobile_l.jpg) 从中北路向东直视同一巷口，两侧校史馆北横窗、B066南墙和灰砖硬地共同定位；另站 [081/r](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820800/imgs/mobile_r.jpg) 可见同一灰石巷口和校史馆墙脚。3张原件2500×2500均实取目检，SHA256依次为 952071b74e0bb711b6663a95286a5048398fd14676027454a45fe8a25db5d48f、d651be09dca4ef64e415368ba3aa47bd308d6a0947e4b92a8347c901f312b5e0、1e9af217d53d9f15467339055fce8dad4ea529ce1e8cac5f1dd1baf3c664e718；原照片不作贴图、不入仓。仅以色调区分北侧浅暖灰与南侧中性灰，实际照片阴影状态不同，不宣称真实材质鉴定、测量砖尺寸或复刻临时车辆。

## 实际模型边界

底版为正式 [cugb-campus-5403110f65ac](https://github.com/isarmg/temp/releases/tag/cugb-campus-5403110f65ac)；真实旧沥青 service w980542748 顶Z=.0499200001m，原OSM概化道路宽3.8m。原B065北墙(140.322,195.684)→(160.552,196.290)；原B066南墙(142.998,204.311)→(172.141,204.840)。局部X143.7–160.1仅在中央路两侧补连续铺地，不扩大中央道路或重做斑马线。不涉及东院草缘/综合办公楼西院，其范围分别从B065东墙、服务路东侧开始。南带内边离B065原基线.20m；北带离B066原基线.24m，旧西门踏面真实最南Y203.69278，X147.35–150.40处北带上缘保守止于Y203.665并做两端短收口，留出旧外门槛与原墙脚。新面仅与原沥青边重叠4mm，顶0.05042m。每一侧使用实际原道路多边形横截面，砖面0.32×0.19m只是照片观感估配，不重建照片中的井盖、黄红柱、车辆、交通标记。两件闭合实体，原旧路、原门窗及原地表均不删除；不声称全巷实测宽度。

## 实际验收
真实Blender4.3.2选择导入正式15原相关对象（含实际原B065、B066各集合、原地表及中北路）。新增两件闭合网格共67.3173㎡，南41.8554㎡、北25.4619㎡。添加前90处原裸地射线与5处旧中央路均命中实际原对象，添加后105处真实场景射线，其中15处原中央路石面仍为原对象，20处范围外新面负例，原西门槛z=.036实际精确点与新面相离。811个旧网格签名5953e50907ca31aa3351df0f6f75ef0d6b0920cd76b1a63456527cf63d9d9105（顶点、拓扑、材质、矩阵、显隐）前后相同，并直接运行旧B066南面384射线、两门槛、90保留原面及31个可逆隐藏原面及旧B065北横窗3射线，全部保存后及独立冷重开一致。候选SHA256 b0e32ae77f19a1e06d8b555edad9c8d33b1bf7012759e0b090315cdda47658c3。局部验收不等同整校发布。

集成在 B066 南面、B065 北面及中北路相关地面构建之后；from b065_b066_lane_shoulders import apply as apply_b065_b066_lane_shoulders，调用 apply_b065_b066_lane_shoulders(scene,data)。回读 from b065_b066_lane_shoulders import check as check_b065_b066_lane_shoulders，readback["B065_B066_lane_shoulders"]=check_b065_b066_lane_shoulders(exterior,active_layers)。不涉及两处已验学17连接。
