# 东北门北排西段独立低屋：实见双坡屋顶（204.71㎡）

用户现场确认东北门东侧两排平房及中间通道、北排之外另外一条路为快递站。此轮严格在现有 `NE-GATE-LOW-ROWS.md` 北排西段第一屋（NORTH[0]）内调整屋面轮廓，不恢复已隐藏的大盒 B103、不改变其他四屋、不增加建筑档案、不修改北侧快递条带/中间通行带。原四角 (351.5,328.8)、(368.3,329.03)、(368.3,341.2)、(351.5,341.0)m，宽约16.8m、进深12.2m，面积204.71㎡。源几何采用屋面四角南侧3.88m、北侧3.862m 的近水平单坡板；该形状与多期影像可见东西向屋脊不符。

## 多期原生影像

坐标 EPSG32650 底图原点 E443707.894406,N4426706.448431；换算 Web Mercator z19/y198500/x431583 核心原图 256×256。四版独立图像西段 N1 原角点约(75–148,47–101)像素，连续中线约 y=72–76，南北两坡亮度/青灰色族明显分开，东邻N2长浅灰屋面另有蓝灰南带，不将其认作已测坡面或扩充遮棚。

|原图|SHA-256|
|---|---|
|[current](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/19/198500/431583)|`2363a4e1686cacaef12853dccc1cb7e66103411d44bfa6a483d9ba8a4a763aec`|
|[34007](https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/34007/19/198500/431583)|`4456641bceaa5f412c6dcc61054f4fc4919d2086a46889df3a61dce0c58d2ca7`|
|[41468](https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/41468/19/198500/431583)|`2ae9f21e760976fe47afaf1f9e182edae7c343bdb0ec2828d6f71f2ad9db1b9f`|
|[49999](https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/49999/19/198500/431583)|`97b6fadef6ff7f3e29001b2020ddbed0afb3a598e80dfa3341d098aa898c7102`|

校方2026年9月30日[教1北小院实景](https://www.cugb.edu.cn/xynews/52393.jhtml)中[原图](https://www.cugb.edu.cn/u/cms/www/202609/30201226a6pp.jpg) SHA `eb10122cd2fa10f5e1807d9d8bfc63b0af656d34ed19555b0d10399e6e411f5b` 见低屋红墙和蓝屋檐，但与南排三个分段未唯一配准，**不据此改本次北排墙色/门窗**。2021[平房区实景报道](https://www.cugb.edu.cn/bdkx/41892.jhtml)相关照片为室内，不作为北排西段外墙证据。四期时相并非实地测高，不以Wayback版本发布日期为拍摄日。原照片不入仓。

## 实体与验收

原共用灰墙、青灰屋顶材质保持。设原估峰3.88m不变、檐3.23m、屋脊按北缘往南约52%估配，实际屋坡/高度未测。两个单独闭合实体为山墙填充及双坡屋面薄体（78mm展示估厚），保留原灰基部且所有顶点在原XY足迹内，不扩大N1或侵入任何通道。原墙及原近水平屋面几何完全保留，仅各加独立可逆 MASK 遮罩；原集合17对象、五屋和原B103归档均保留，新增在独立集合。恢复时可关闭新集合、停用两旧件MASK。未补任何用途、门窗或附属设施。

`apply_ne_west_roof_gable_2027(scene,layers)` 在原两排、快递站之后；`check_ne_west_roof_gable_2027(scene,layers)`。使用真实 `twelfth-combined.blend` SHA `8ad71e131ef09da6f9fcfce11e4dd6cadd2a1de2f1dd0aae9f60c8c14f0fb9cc` 选择性append115原件，Blender4.3.2 实际应用/保存及独立重开。重开115原件原网格/位姿/显隐/材质等签名保持（两目标仅新MASK），36个真实双坡首击，旧两排546地表/1638通行探针与81连接点、五屋检查完全通过；原快递站84对象、216地表/1080通道及5窄檐/4开放天空检查亦通过。独立小夹具不是22场景最终总装；根负责完整旧验收。
