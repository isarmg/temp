# 学10楼 B015：三段相接四坡红瓦屋顶

在正式 `b20b673d1b31` 原始 `scope-layers` 中 B015 / w244249226 是12点阶梯式楼体，现有15.2m估计主体高度且原屋面未精修（`FACADE-COVERAGE.md`明确“未核”）。旧北立面、门、南凹庭等几何保持。新查的两期 Esri Wayback 高清图在原 UTM 坐标转换叠划B015，确认整个东西向楼呈三个相接的红瓦四坡屋面，中央为长屋、两端小翼。不是从邻近餐厅或学14借用屋面；学14 U形平屋面、餐饮中心弧形楼和两者之间方格铺地是独立定位锚点。基线为平顶，实景[校方2026年5月12日活动原图](https://www.cugb.edu.cn/u/cms/www/202605/13161042jn2e.jpg)右侧可见学10浅灰框梁砖面之上的倾斜瓦坡与檐线，也补证屋顶坡面，不据单幅地面照片确定所有斜坡高度。原图较浅灰红/棕灰，航空图显红褐色，故选低饱和暖红瓦。原图 SHA-256 `09185dc8ff4c171d2b5ebc99ebb5b7c91316d9300fa24db58d8240725b3a9741`。

## 两期实际采集信息

在B015中央屋顶内的Web Mercator点 (12950939.726036612,4864488.405471912)，Esri服务原始metadata查询返回：

- [2025_r07 30cm resolution metadata](https://metadata.maptiles.arcgis.com/arcgis/rest/services/World_Imagery_Metadata_2025_r07/MapServer/identify?f=json&geometry=12950939.726036612%2C4864488.405471912&geometryType=esriGeometryPoint&sr=3857&mapExtent=12950859.726036612%2C4864408.405471912%2C12951019.726036612%2C4864568.405471912&imageDisplay=1024%2C1024%2C96&tolerance=1&layers=all&returnGeometry=false) 真实采集 `20250423`，LG02 0.34m，sample 0.30m，SRC_ACC 8.47。Wayback tile version49999。
- [2026_r12 30cm resolution metadata](https://metadata.maptiles.arcgis.com/arcgis/rest/services/World_Imagery_Metadata_2026_r12/MapServer/identify?f=json&geometry=12950939.726036612%2C4864488.405471912&geometryType=esriGeometryPoint&sr=3857&mapExtent=12950859.726036612%2C4864408.405471912%2C12951019.726036612%2C4864568.405471912&imageDisplay=1024%2C1024%2C96&tolerance=1&layers=all&returnGeometry=false) 真实采集 `20260111`，WV02 0.50m，sample 0.30m，SRC_ACC 8.47。Wayback tile version12718。

影像的发布日不当成采集日。原始模型 EPSG:32650 UTM原点 E443707.894406 / N4426706.448431，按 WGS84 UTM inverse → EPSG:3857 → z19 网格投影检查；影像有高楼/倾斜偏移，绝对落位不当成测绘。关键屋顶的原始3片下载记录：

| Wayback版本 | z/x/y | SHA-256 |
| --- | --- | --- |
|49999|[19/431575/198503](https://wayback.maptiles.arcgis.com/arcgis/rest/services/world_imagery/wmts/1.0.0/default028mm/mapserver/tile/49999/19/198503/431575)|8ba5be867608aea765e91e480e1bddd8322b2405149ae41efce0a0b4474c218b|
|49999|[19/431576/198503](https://wayback.maptiles.arcgis.com/arcgis/rest/services/world_imagery/wmts/1.0.0/default028mm/mapserver/tile/49999/19/198503/431576)|6bdcd8be823a98b4148409fa75f56107ebaaffa7ff2193f10087bb39f92ac508|
|49999|[19/431577/198503](https://wayback.maptiles.arcgis.com/arcgis/rest/services/world_imagery/wmts/1.0.0/default028mm/mapserver/tile/49999/19/198503/431577)|d9d507614894098fe6f634a5cc0a6836c0d3636e3e16081fa145a3490575ff08|
|12718|[19/431575/198503](https://wayback.maptiles.arcgis.com/arcgis/rest/services/world_imagery/wmts/1.0.0/default028mm/mapserver/tile/12718/19/198503/431575)|5d55d84d3bca028c80534c2060271384073167b11d6139b905828a9431ea48c0|
|12718|[19/431576/198503](https://wayback.maptiles.arcgis.com/arcgis/rest/services/world_imagery/wmts/1.0.0/default028mm/mapserver/tile/12718/19/198503/431576)|23833b4fc684bfeb315ab15d61c574715d16e93dea8ebe20a411335a24fe8473|
|12718|[19/431577/198503](https://wayback.maptiles.arcgis.com/arcgis/rest/services/world_imagery/wmts/1.0.0/default028mm/mapserver/tile/12718/19/198503/431577)|5753b03952596e8a2a36b8d1e88a08864448e8b183cd0a8b1e288f276fc4b7fe|

## 新几何与验证

采用中央北长墙端点定向、原12点局部坐标转投。中央长坡约66.9×16.33m、两翼约35.55×15.78m和32.22×11.2m，含约0.12m名义挑檐。三段四坡各自有东西长脊和短端斜坡，依现有基准檐（原实体顶部＋0.06m）、中央升高2.45m、西翼1.73m、东翼1.37m拟合视觉；**屋脊、挑檐、坡高全部是估设，不是实测**。保留原楼根、15.2m现有档案主体高度、底面、所有窗墙和地面，不启用老照片纹理、不猜屋顶通风、天线、室内用途。新增3个闭合坡实体以Blender Exact Boolean union合成一个相连可编辑实体，重叠交界实际成谷，不叠放渲染虚面。

本批真实 Blender4.3.2 独立局部：原12点合成壳（原数据15.2m＋0.04基准）不改变顶点；新roof闭合连通、全流形正体积、35面；中央/两翼/重叠区共405条真实垂向BVH表面探针及6条外部无物探针通过，原壳顶15.24m、名义檐15.30m、中央脊17.75m。实际 .blend 保存后再次重开并同样通过。这里只声称局部实际运算，不冒称完成整体发布。接入 `refine_dorm10_hip_roofs.apply(scene)` 在B015外观全部新增后；最终 `check(scene)`。
