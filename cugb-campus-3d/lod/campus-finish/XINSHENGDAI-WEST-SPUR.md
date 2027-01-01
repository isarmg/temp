# 新生代广场西缘：B030东北端旁实见浅色短支径

三版原生航片同位可辨：从低红瓦 B030 东侧靠近北端处，沿东西向越过草地西界，至树冠前约7～9米的浅色矩形带；在 12718、41468、49999 均有，具体宽度与两端受树冠、阴影和屋顶视差影响。用项目现有 EPSG:32650 米制零点 E443707.894406/N4426706.448431，实际取 z19 x431575–431576/y198501–198502 共12个256²瓦片，并以同一坐标系投影。原生像元约0.229m，重采样不是测绘。影像版本号不是拍摄日。

| 航片版 | x431576/y198501 SHA-256 |
|---|---|
| [12718](https://wayback.maptiles.arcgis.com/arcgis/rest/services/world_imagery/wmts/1.0.0/default028mm/mapserver/tile/12718/19/198501/431576) | `799c58fff6cc4ffb1c51f35f3fd4aabe7d0d4c74a3cfb6add74a86512ecd2a24` |
| [41468](https://wayback.maptiles.arcgis.com/arcgis/rest/services/world_imagery/wmts/1.0.0/default028mm/mapserver/tile/41468/19/198501/431576) | `8e21215223e6379ec426ee296738f7cb5ee51b1c77ffef9673c12ba82fe48e63` |
| [49999](https://wayback.maptiles.arcgis.com/arcgis/rest/services/world_imagery/wmts/1.0.0/default028mm/mapserver/tile/49999/19/198501/431576) | `0ec0bb1e226c3b22be69f52a7580c771327c7699e26cb59dc555bac06c76ce58` |

B030原建筑依据独立的校方 [100/r](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820819/imgs/mobile_r.jpg)、[101/f](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820820/imgs/mobile_f.jpg)、[102/l](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820821/imgs/mobile_l.jpg) 与上一轮 [B030实景低红瓦楼](B030-LOW-HALL.md)；其北端东墙被树遮挡，不据此认定有门或入口用途。2022校方[景观揭牌](https://www.cugb.edu.cn/xynews/43236.jhtml)的[鑫园原图](https://www.cugb.edu.cn/u/cms/www/202210/311306539ob3.jpg)（5974×3983，SHA256 `300715c924322a9d8b43cfb304471d6ef452bd0a562ef92a07f1309acc61b74e`）说明园中可见真实草间踏石，但背景红砖低屋可能与B022/B030相似，尚不能证明就是本处，故不把图中草缝、踏石数、屋墙窗组套入本次支径；只按三版同位航影建简洁浅色连续硬地。

实际检查既有整校实体：旧 B030 东墙低基脚约 x−75.38；y273–274、x−75→−67中段是实际原裸地 Z−0.02、草坪顶 Z0.024，没有既有道路或硬铺面；旧几何节点绿篱在(-73.023,272.365)与(-73.150,276.663)之间存在实际缺口，正与亮带吻合。保守建 x−75.02 至−70.42，y273.03至274.03 一条4.60m×1m浅色支径；西端距楼基脚约0.36m，东端在原树冠低枝之前保守截断（初试8m与旧“树冠085”约1.70m处相交，既有真实树完整不动），不加门槛、不挪树、不延伸到未辨清处。西端低面随原裸地缓接草皮，旧地表本体保留；全部只生成一个闭合实体，无碎石砖、无外部照片材质。

还核过北东曲径外延：两期航片可辨旧y271.4端头之后还有较浅带，然而整校现有真实GN绿篱(-14.891,271.694)、(-16.367,271.645)、(-18.905,273.982)等正在其位置。没有新的近地相片证明确切通行关系，本轮不延伸、不删现有树篱。原新生代连续曲径及其已核两三向分叉、草坪、B030全部旧实体、北马路和地标原样不动。

入口 `refine_xinshengdai_west_spur.apply(scene)`、`check(scene)`；定位和验证由真实世界坐标、原草地/裸地、绝对高度1.76m（相对最高铺面1.706m）的向下场景射线、预期新实体闭合体及旧真实GN绿篱实例位置签名实施。

实际底版：第十一整校 `eleventh-combined.blend` SHA256 `ea44c6998a7bef469490f5c39201fd439ec9060ac34630842c9e39fe1a738571`；选择性附加完整原草皮、曲径、B030、道路、原绿篱和真实树冠等区域实体。初试8m因现有树冠低处真实命中被拒，按原影像仍清楚的一段缩至4.60m，未改旧冠或降低净空要求。真实 Blender 4.3.2 新候选首验通过1771原地/净空射线、735新实体及边界探针，42个旧网格签名和3个邻域实际可见GN绿篱实例变换不变。保存候选 SHA256 `b42810f8d5c832b1668befe13c275544f04acf2d8dc049622f737b6073d76382`。不作为独立总场景发布；根重新使用同一入口全场验证。

独立第二个 Blender 进程重新打开保存候选，735新实体及边界射线、1771原支撑记录、42个既有网格哈希、3个实际GN实例世界变换再验全部通过。
