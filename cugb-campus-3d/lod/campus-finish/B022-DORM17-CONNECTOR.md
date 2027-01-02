# 教工餐厅至学17西路 · 补齐8.4m实景石铺连接

校方独立站点 [094/r](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820813/imgs/mobile_r.jpg) 与 [095/b](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820814/imgs/mobile_b.jpg) 实际取得2500×2500原图并目检。094/r画面见学17楼南入口、临时车辆遮挡及近端大块矩形灰石板，095/b从另一站回望同一入口和教工餐厅，同时明确显示西草坪外灰石铺面至该南入口之间连续。原图SHA256分别为 `7bfb0ef5e9eff6e2ef556712eb9b6aacbb3ccad904bf3c82159c899236994ebb`、`f66f05d42840760563dcd573e35077fcb6d8c6f5406001437b320e1f1762a44f`；不把原图复制入仓。树木、车、地面临时破湿处均不新增；095/b中的淡黄残线明显邻草缘但094/r未见贯通，故不将其延伸入这段。

正式 [cugb-campus-5403110f65ac](https://github.com/isarmg/temp/releases/tag/cugb-campus-5403110f65ac) 的实际Blender对象选择导入核对，确认 `B022东南广场 · 连续石铺面` 最大Y=271.600006m，`学17楼西侧 · 灰石步道` 最小Y=280.000000m，原 `w544569993` 沥青面 z=0.0522000007m；`学17楼西侧 · 圆弧灰石缘` 最小Y=278.65m、`学17楼西侧 · 狭长草坪` Y=278.775m。保守补齐Y271.6–280.0的8.4m铺面，起点继承B022原最后一段西边35.55/东边44.1，终点与学17已建西路的真实GIS west与草缘外侧相接，新增面在Y278之前收窄至原草缘外3mm。原边界数值是已建模型坐标，并非现场测绘；不外推东、西院子，不改单体B027。

仅新增一个连续封闭实体，使用B022原灰石正常错缝材质，承接旧沥青、原B022侧翼接道和旧学17西路微小标高变化。起点仅高旧沥青0.2mm，终点与旧学17路一致。旧侧翼接道最高0.066m，新面低于其顶面；草缘、灯及草坪保持原状。原施工材质连续，不增加虚假分缝实体。

集成：在 `apply_dorm17_west_path(scene,data)` 后调用 `from b022_dorm17_connector import apply as apply_b022_dorm17_connector` 的 `apply_b022_dorm17_connector(scene,data)`。
回读：`from b022_dorm17_connector import check as check_b022_dorm17_connector`，`readback["B022_dorm17_connector"]=check_b022_dorm17_connector(exterior,active_layers)`。

实际 Blender 4.3.2 选择导入正式15真实对象（并导入B022、B027父对象以保留真实世界矩阵；只重建夹具标识集合，不重建几何）。新增面 61.8143 平方米、一闭合网格；加入之前12处原道路射线命中原w544569993；加入后42处真实整夹具射线探针覆盖新面、南北两端旧铺面和原学17草坪。249个已有网格顶点、面、材质、世界矩阵、隐藏状态的综合指纹为 74ea118fa9a2bc62d8f69c4ef4f68a9d62e1a233394f65ea3d28f99810bff2d7，加入前后完全一致。旧B022原模块1003探针、连续面2190物理探针+4333石板中心+2616边缘+196孔与294孔边探针、学17原西路15探针和草坪11探针均通过，无改动原检查。

独立冷重开候选文件后，所有旧检查、新42探针及249个原网格的指纹完全一致。候选BLEND的SHA256为 1cd404b77b134cb1bdd3a37028d66ed1219c4403237c4f026e365ad99a01bed6。非整校发布。
