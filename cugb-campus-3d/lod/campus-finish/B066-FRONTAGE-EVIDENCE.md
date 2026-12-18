# 求真西口现场核对：B066 后勤门前

[校方全景](https://www.cugb.edu.cn/pano/qjxy/b/) 077/6664841 f 面直接看到三件不同构造：门槛处深灰小斜块、铺到白砖墙脚/门台阶的灰砖人行带、临路连续浅赭缘石。077/l 同一机位向东复核延续；独立 078/6664840 r 面从中北路向东核对 B066 西角、开口平接和四球列。门槛斜块不是横穿人行带后的缘石降口。

在 SHA-256 `d606624410d55b3e3f974dcb72d79cc3ef4a1c94158514d63fdf12f38c8406a4` 的 b972 正式 Blender 实读：x146.20 m 门台阶北缘 y260.899 m，既有步道只到 y261.651 m，0.752 m 净缺口。y261.010 / 261.240 / 261.520 m 三点击中 z−0.020 m 的 OSM 裸地。0.991 m 是到墙体基线而不是净缺口；墙脚突出和门台阶保留。原缘石 x145.33–147.39 m 错降，门前同一近缘约 z0.068 m、邻段约0.128 m。恢复同一临路线的连续高程，只补已观察 x142.34–150.65 m 人行砖和门槛斜块，不把面积加到车道宽。

Google [431579](https://www.google.com/maps/vt?lyrs=s&x=431579&y=198501&z=19)、[431580](https://www.google.com/maps/vt?lyrs=s&x=431580&y=198501&z=19) 和 Esri Wayback 34007 [431579](https://wayback.maptiles.arcgis.com/arcgis/rest/services/world_imagery/wmts/1.0.0/default028mm/mapserver/tile/34007/19/198501/431579)、[431580](https://wayback.maptiles.arcgis.com/arcgis/rest/services/world_imagery/wmts/1.0.0/default028mm/mapserver/tile/34007/19/198501/431580) 的四张 z19 原片复取，哈希与前轮证据一致。EPSG:32650（E443707.894406/N4426706.448431），约0.229m/原生像素。图上能定位阴影、楼角和斑马线，门前被屋影遮住，原模型0.75m的缺口仅约3.3像素。开口的灰色硬面、四球跨度与可用机动车净宽不得混用；两侧完整路缘、纯车行宽和东端的具体弧线仍不能证实，本轮不动其平面线形。

在既有求真路西口和 B066 北门/北墙构建完之后调用 `refine_qiuzhen_b066_frontage.apply_qiuzhen_b066_frontage(scene)`，保存、重开并调用 `check_qiuzhen_b066_frontage.verify_qiuzhen_b066_frontage(scene)`；运行原求真西口与相邻对象回归。旧步道全部原始底层面保留，追加局部灰砖；旧缘石只抬回照片否定的降口处的 z，不改变 x/y。该模块不移动原台阶、门、四石球、主路、黄线、B066 墙和学19梯井。
