# 东操场东缘、教5西侧树冠带：六处相对可辨冠团

## 缺项及实景证据

- 新校方[2026-11-01秋季运动会报道](https://www.cugb.edu.cn/jdxw/52636.jhtml) 记录10月29–30日活动。高清原图 [01142846oc0j.jpg](https://www.cugb.edu.cn/u/cms/www/202611/01142846oc0j.jpg) 6592×4395，SHA256 `3cb1429a379ea346d1223ff01afa0fc504e07f796c823f754e46f693f68b4930`。照片中 B017逸夫楼、B006教5楼两翼、东操场白色练习墙与场边三高杆位置相互吻合；教5西侧至主足球场东缘之间明显成列较高绿色冠团，遮住中下层。原图约 x2200–4520、y1660–2170，既有高杆和白墙前方无遮挡，冠团主要在其东侧校内绿带；不是东门或摇篮路树列。
- 独立校方[2026-12-07雪景](https://www.cugb.edu.cn/dgsh/52980.jhtml) [071723283eyc.jpg](https://www.cugb.edu.cn/u/cms/www/202612/071723283eyc.jpg) 3535×2357，SHA256 `d6895c1e576c1a791dc5e5a929f33c46241358fce76fd68ecb8e874efd4e9e33`，同一教5西面上部、树冠枝梢和近场地关系可辨；[2022-04-08能源学院东操场排球报道](https://ser.cugb.edu.cn/c/2022-04-08/751774.shtml) 的[200224.jpeg](https://ser.cugb.edu.cn/upload/resources/image/2022/04/08/200224.jpeg?r=1649386857785) 1280×960，SHA256 `1325ca3b0ae9de1b12b3f4f5cb4c40dedca07c3842aa97dae15cec91e4547511` 又从较北角度显示相同连续枝冠遮挡带；不凭这些地面照片作树种、年龄或逐株普查。
- 原模型绿带树木模块依据已有 park/garden/grass 多边形生成，在此场地边与B006之间不具原单独绿地范围；原地表、草地模型和既有其它园林保留。实际原地面、植物相关集合的本地夹具在x377..394、y−45..48未见旧成列树体；应用前对六锚点及其邻域54条从上方垂直射线全部直接命中原地表，未发现已有树冠或构件被覆盖。全校完整模型仍须根集成时再次执行该检查。

## 航片锚点及明确尺度边界

当前位置[Esri原生北片19/198505/431583](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/19/198505/431583) SHA256 `d09cda9fa98cb3040dd3728b1f08bc91a1434a894591f062977db3fa28799c94`、[南片19/198506/431583](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/19/198506/431583) SHA256 `c9eea8c62b408de6bf73ef2011369205775377da0d3ea85a4ccfc60797ce34d9`，与右邻列431584一并拼接辨认教5屋顶、原足球场和二者之间的连续树冠。当前冬季原片枝梢较易区分六个显著冠团，其他冠幅相互重叠，不能准确认每株。[中心锚点精确位置元数据识别](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/identify?f=pjson&geometry=116.34514373508641%2C39.988915901891396&geometryType=esriGeometryPoint&sr=4326&layers=all&tolerance=2&mapExtent=116.3441437350864%2C39.9879159018914%2C116.34614373508641%2C39.98991590189139&imageDisplay=512%2C512%2C96&returnGeometry=false) 返回真实采集2026-01-11，WV02/Vantor，原始0.5m、绝对定位精度8.47m。另对照Wayback [41468北片](https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/41468/19/198505/431583) / 南片、[34007](https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/34007/19/198506/431583) 与[49999](https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/49999/19/198506/431583) 同位置，暖季冠团同处绿带；发布版本不等于实际采集日期，暖季难以逐株分出正投影中心。

以原生256×512上下拼图（列431583、北行198505）读取可辨冠团像元中心，WebMercator→UTM32650，以项目原点E443707.894406/N4426706.448431计算相对既有地块锚点。取六处不等距位置：

| 模型冠团 | 原生像元 x,y | 模型 x,y (m) | 视觉冠高/半径 (m) |
| --- | --- | --- | --- |
| 北1 | 223,70 | 383.28,43.67 | 13.2 / 4.30 |
| 北2 | 229,148 | 384.52,25.87 | 15.0 / 4.58 |
| 中3 | 229,205 | 384.43,12.87 | 15.6 / 4.55 |
| 中4 | 225,269 | 383.40,−1.72 | 14.1 / 4.34 |
| 中南5 | 221,325 | 382.39,−14.49 | 13.6 / 4.85 |
| 南6 | 220,397 | 382.04,−30.91 | 10.8 / 4.08 |

冬季原生影像用于相对中心估配，树冠投影中心并不等于实测树干中心。按照实际B006楼高18.8m与实景冠顶比例估配冠高，南端较深绿小冠团仅描述可见外形。所有冠高、顶冠半径、枝干分叉及叶片颜色均为校园表现模型，无准确树种、树龄和枝位资料，不能当树木调查。模型六冠团不代表真实全带只有六株；其余重叠部及低矮灌木不复制。保留原地块及已有树，不补围栏、步道、花床等未知设施。

## 原生模型与验收

新增6个独立分枝干实体网格及6个独立可编辑Geometry Nodes折叶实例点对象，沿项目已有共享折叶母版方法，用程序性椭圆折叶、渐细枝干、非等距枝杈和不规则透空冠廓表现校园晚春季节色调，不用照片贴图、简单实心绿球、外部植物模型或实际树种标记。共4392个可编辑折叶实例（每冠732），一个共享母版仅供实例，不直接加入现场。六处树根及底部邻域在现有校园边界内且不占道路、既有建筑或场地区域；实践墙东侧冠缘保持1.2m以上水平余量；冠下最低叶点近似净高4.199m，不阻断原小路，未改动旧建筑和杆。实际半径与叶点限制按各原生像元冠团范围估配，不增其它未见株。关闭本集合恢复原模型。

实际基线为根第四批 `fourth-combined.blend` SHA256 `7ff3ca44cdc8949c0e014332ad10d8525d401d0041f51b23e8c92786656317c7` 选择性append真实原地面/道路、运动场、绿地及相关旧树集合504对象，再经上一批已验证白墙7对象，成为511旧对象真实夹具。Blender4.3.2实际应用→保存→重开退出0：新增12个编辑对象，6个真实闭合正体积分枝干Mesh，6折叶点对象及4392个实际展开实例，4392冠包络位置检查、54应用前未见旧树/原地表检查、54原地表实体支撑、54原地块位置检查；根/枝低位附近原边界最小净距1.216m。511旧对象网格SHA、世界变换、父对象/集合、显隐和修改器签名未改变。重开旧练习墙7mesh、33数字/40漆线/14墙体、546前碰撞记录/21支撑仍通过；主球场十四草带7448.47㎡/两球门、三高杆18独立灯头也通过。未并发重开完整全校园，根最终集成再执行完整旧检查和22场景确认。原照片、航片不进入仓库或纹理。

接入 `from refine_east_field_tree_row import apply_east_field_tree_row, check_east_field_tree_row`；旧足球练习墙及原3杆、底图完成后 `apply_east_field_tree_row(scene,parent,active_layers)`；读回 `check_east_field_tree_row(exterior,active_layers)`。独立验证 `test_east_field_tree_row.py -- apply layers.json.gz out.blend` 或 `-- readback layers.json.gz`。
