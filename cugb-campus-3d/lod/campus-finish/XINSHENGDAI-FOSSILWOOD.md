# 新生代广场 · 2012校庆赠硅化木展品

新增的是校方公布的2012年60周年校庆中国黄金集团赠送的硅化木化石，不把它当活树、临时雕塑或任意景石。原园路与草地不重做。

| 可复核证据 | 用途 |
|---|---|
| [校方硅化木介绍](https://www.cugb.edu.cn/xyfg2/41261.jhtml)；[原近照](https://www.cugb.edu.cn/u/cms/www/202104/14081234ce0g.jpg)，4032×3024，SHA256 `242c2a0b92c093a4940605564da4073934fec8e91bf98b72b2041d935ba671bb` | 名称、2012年赠送属性、暖棕色矿化纵纹、三大自然断段、宽大东端、灰色断层面；原近照后方红白高层及红屋顶低房与全景同区域一致。图片不是精确竣工测绘。 |
| [校方098/6664820 r](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820817/imgs/mobile_r.jpg)，SHA256 `5c193544c365d0a7a3f67250032176ae6e64937d101cd46a4a86e7d0e39bdcff` | 从南路看低红灰教工餐厅西墙、倾斜树及相同横卧三段硅化木。木的西端旁实见一块解释牌，但字小且不定其几何，本轮不建该牌。 |
| [校方099/6664819 f](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820818/imgs/mobile_f.jpg)，SHA256 `172250c6062115bdc352d8289b92ed2545d83789a3f5ffde07f2cdb197aeab88` | 独立站从更西看同一标本、红屋顶建筑和草地关系。照片中的周年文字展板等不建。 |
| [Esri Wayback 41468/z19/198501/431577](https://wayback.maptiles.arcgis.com/arcgis/rest/services/world_imagery/wmts/1.0.0/default028mm/mapserver/tile/41468/19/198501/431577)，SHA256 `d180925d3f25595ed62656b873596cf7ed9e08db3d07d175d2a188de7e2b8922`；[49999同片](https://wayback.maptiles.arcgis.com/arcgis/rest/services/world_imagery/wmts/1.0.0/default028mm/mapserver/tile/49999/19/198501/431577)，SHA256 `7037ab77623e8774b98a07117efd2935146cb77c7160e88f8bfbafd0e9ead55e` | 两个版本在同位置见约4m横卧长条。第三版[12718同片](https://wayback.maptiles.arcgis.com/arcgis/rest/services/world_imagery/wmts/1.0.0/default028mm/mapserver/tile/12718/19/198501/431577) SHA256 `0707a50c1b172c0a644ad72f048d09da9558326ec151d63b4b57bb28a12a49fa`（2026冬版）该点处于建筑长阴影，不能独立确认标本轮廓，也未证明已移走。影像版本日期不等于实拍日期。 |

三期各读取周边拼片，地理参照为原校园零点EPSG:32650 E443707.894406/N4426706.448431，GDAL回算5m格；长条中心约局地(x−1.6,y249.55)对应z19原生片(431577,198501)内像素(72.2,204.4)。旧航像共同能辨的长条约x−3.6…+0.6、y249.4–249.9；原生投影像元约0.229m，不能从放大图推论毫米级位置。模型取长4.28m，从西小段至东端较粗，名义截面约0.6至1.0m；两个宽断口、圆周粗糙和纵向条纹由程序网格/材质保守估配，不复刻自然化石每一裂纹，不用照片贴图，也不散布任何碎石/木屑。近照中西中部下方见一薄暗灰垫座，新增一个闭合低托座；东段直接接原草皮。真实树冠位置、原道路及树不移动。

总装接口 `refine_xinshengdai_fossilwood.apply(scene)` 放在 `refine_xinshengdai_paths.apply` 后，原自然分枝树干和原草皮可用；`check(scene)` 重新检验3个闭合石化木段、一闭合托座、真实开裂缝、底部实接触、旧草皮和111.2m曲径签名不变、合并树干避让、旧路不被覆盖。

实际夹具选择性append自根第六前四组实际完整blender保存件 SHA256 `9e24f7258541bcef1bc7d9aa94ff988ffc6c303b50f8f76522616f658ff205b5`；含原草坪、原边界草皮、原道路曲径、完整自然合并树干及原常规乔木。最终候选实体4网格、78独立探针另核全部三石化木段顶点对旧草皮/旧道/树的实际BVH，旧曲径2个真分岔、111.2m原中心线、1.06m原名义宽均在apply前后通过。最终保存SHA256 `738e3ca733d5e7d8746fad8702f8f63bab2d07f8a0a53f8ee710f26bb09c5258`。不额外渲染，完整版由根独立执行。

Blender 4.3.2独立新进程加载最终候选后，旧原曲径校验与新78探针全部再次通过；日志 `candidate-final.log` 与 `reopen.log`，测试夹具为真实场景原物体选择性append（不是手工占位模型）。
