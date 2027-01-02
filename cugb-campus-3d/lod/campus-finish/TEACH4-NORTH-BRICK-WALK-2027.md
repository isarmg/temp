# 教4楼北凹院 · 独立小灰砖步带

原模型 `TEACH4-NORTH-ROAD-SURFACE.md` 只把既有 w627111140 的 40m 直段材质修为浅灰大石板，明确区分路南侧小砖步带但不补其几何。实景013/f 可见草院与前景连续小灰砖及浅石缘，013/l/r 在沿路两个方向核对大板道路旁有独立窄步行带；在官方012/l的另一站也清楚看到连续小灰砖、近楼角及浅石缘。实际正式15局部检查发现教4北凹院 x318–348、y158–166 部分除原道路外主要是通用地表，而此可见步带未表达。本轮不重做北路，不改道路宽度或标高，不恢复围栏、共享单车等临时设施，也不声称完整草坪范围已测绘。

## 真实照片与航影

- [012/6664906 l](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820731/imgs/mobile_l.jpg) SHA d4f84c0611d32e606a2ee21e2dfd0fa43065181f0a74478b15f8d90079420130。
- [013/6664905 f](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820732/imgs/mobile_f.jpg) SHA 9a5614f7815de0bc4a476ba2349a43e04def3d074d112497a01e1e07ee3d7875；[013/l](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820732/imgs/mobile_l.jpg) SHA 7329095798db845f40e4ef0087eb44641cfbb15795c10fa507bba6a896341a09；[013/r](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820732/imgs/mobile_r.jpg) SHA 38b8e25d1a978573edfc6707238055b2b746000205840f1f5a8b8b8e2b6d422b。均原2500²。012站与013站独立摄位；013三朝向并非三次独立测距。
- [现行 World Imagery](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/19/198503/431582) 与[相邻列](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/19/198503/431583)，原生256² SHA 3a0066bcd8d2dffedcea586b2ea4d0ab206b497625781724e0bd2b0c75e1d7ef、ba0715a5e3d9bbd0e2f345c082ed39d0a1d548ee268b4c736e2932838a2f3b74；[Wayback34007](https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/34007/19/198503/431582)、[49999](https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/49999/19/198503/431582)及相邻列原图直接读取。两核心SHA ea83eb6cbbde45417df858bd6b4d999c86d95a75525de891d76ddd840ff929de、a80453d231e275be02a6ad0cf0a186960e41c3df847c665afde13cfcff3f8775。采用WGS84 UTM50N原校坐标原点E443707.894406/N4426706.448431反算并叠旧B029及道路形状。航影北凹院与楼翼可核，冠/影遮住窄带边线，故只确认定位关系，不能从放大瓦片测出步带宽度或高度。保留旧道路相对位置，不能由此证明旧OSM路准确空间配准。沙盘012/013 marker分别(.261,.015)、(.281,.015)，反算约(325.60,176.46)、(350.30,177.93)m；与旧路有偏差，地图拟合并非GNSS控制点。本轮定位以实见步带紧邻原模型道路南缘的相对关系为主，不改原北路位置。
- 2026新校方[校友返校](https://sem.cugb.edu.cn/c/2026-08-12/855699.shtml)读取前12张高清照片；多为室内或不带北凹院定位点，不作为该步带2026现状证明。2026后勤[314527照片](https://hqjt.cugb.edu.cn/upload/resources/image/2026/09/08/314527.jpg)是教2–教3夹道，不误用为教4；现有教2–3路组件不重复。

## 实施边界

以旧真实道路南边（名义宽5.00327m，z=.0528m）为几何约束，仅取X319.0–344.3m，即中央北凹院中段，不延伸至两侧旧建筑翼或其他道路。新带占原道路南侧约1.57m、长度约25.32m，边缘按路实际南边线求交，浅灰砖宽0.21m/行0.105m为图面估设非测绘。新小砖体独立闭合，程序砖纹不使用照片；临路和临草两片浅石边独立闭合，顶高分别.1518/.1668m，步带顶.1428m，比原路高约0.09m。新带不与旧路重叠，不改变旧北材质、原院树、原楼和其他已验组件。相片仍证明存在连贯步带，不代表截至2026的全院实测。

装配入口 `apply_teach4_north_brick_walk_2027(scene,layers)`，安排在原教4北路材质之后。独立复验 `check_teach4_north_brick_walk_2027(scene,layers)`；再执行原 `refine_teach4_north_road_surface.check`，保持既有400+25验收。

## 原生实体保存与冷重开验收

从共享已核SHA正式15模型选择性append实际 B029、北路、校园地表、周边草木和旧关联对象，递归链接其原父链，重放既有北路石板材质并通过原425处检验；先另存真实旧夹具，再独立Blender4.3.2进程打开此旧夹具后进行新增。旧夹具SHA256 `9fc5ba1d9a8579f44b04110dcead6c790c918e21aed208c5d7afd80d54322ff7`，候选SHA256 `eca1c3c44b899fb8eaf12b2c59c5f5d8a8e51a5d771dc6e6fd54d3035698d0fe`。871旧件的世界矩阵、原始顶点/面索引、原材质槽、父级、显隐及修改器签名施工前后与独立冷重开全部一致（0 mismatch）。3个可编辑正体积闭合网格，面积39.72㎡、长度25.32m、体积7.1649m³；909旧裸地实际射线、909新表面射线、153原道路探针、57外围控制点全部通过。旧北路400材质掩码+25原材质范围外、1原遮挡重射全部仍通过。没有修改任何旧模型对象；整校和其他场景由根统一独立检验。本脚本实际顺序：`fixture`（从正式15选择追加＋原北路材料）、`apply`（打开刚另存的旧实际夹具）、`check`（独立冷打开候选）。原始校园实拍和航图不入仓。
