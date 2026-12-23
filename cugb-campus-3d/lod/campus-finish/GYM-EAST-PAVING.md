# 体育馆东侧停车铺面与树穴

这一处与已校正的摇篮路体育馆北主路、东北高梯及磊园北入口是三个不同区域。本补丁只改变其南侧体育馆东厅至磊园草地之间的旧裸地与旧窄沥青模型，不再次修改北路或园中景石。保持原 w658100016 服务路中心及现有体育馆、入口踏面、全部原乔木、草地和其他设施；不摆实车、不复刻可识别车牌、不凭照片推断停车位个数或交通管理规则。

## 新区域的真实依据

[校方全景 112/6664806](https://www.cugb.edu.cn/pano/qjxy/b/) 位于体育馆东侧，从银色弯檐、外倾肋与东厅门组确定地点：
- [112/f](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820831/imgs/mobile_f.jpg) 可见浅灰长石板、边线、两端可辨的三株小树及方浅石缘木格树穴；车辆遮住一部分树穴，不推测完整停车标线。靠馆侧东北的低修剪绿篱在原东厅入口北侧。
- [112/l](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820831/imgs/mobile_l.jpg) 反向看南侧，可见同一地面连续两条黄线、浅灰错缝石板及横向暗石带。照片中车与移动护栏不固化为永久物。
- [112/r](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820831/imgs/mobile_r.jpg) 核对另一侧停车及石缘木条树穴；同一摄影机立方体面不算独立站。
- 独立摄影站 [115/f](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820834/imgs/mobile_f.jpg) 、[115/r](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820834/imgs/mobile_r.jpg) 从磊园石景向体育馆侧看同一长停车带、行道树和灰色硬地；确认区域关系而非整条边线的测绘。原图完整2500²，SHA256：112/f `63e8e33fe46a7b83790cfb7a71735ebbc9736fd68dc26a9345456ba98a2df8ac`；112/l `36414d1aacfe4d1b909b183f54092af384c95972f2f961cc37cbbc5c404c2db2`；112/r `4ba508dc8560edbeaba8a4d96e7af23c064942f4ce36c15d4d28d2e8fb106964`；115/f `d9c90844aeb568e166fa190cc5dab3675f83c40004c130ac190a978f55d51c45`；115/r `abbe7373b0f88a13eb704a5399c7537de2bd631b068dc993e6e7550a423bcabf`。图片不入仓或覆贴模型。

实取 [当前 World Imagery](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/19/198504/431577)、[34007](https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/34007/19/198504/431577)、[41468](https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/41468/19/198504/431577) 与[49999](https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/49999/19/198504/431577) 四组原生 z19 三行 198503～198505 / 两列431577、431578 的24个256²图片。EPSG:32650 校园零点 443707.894406 / 4426706.448431，经 WGS84 转 Web Mercator，原生像元约0.229m。可辨原体育馆东长边、邻侧硬地、车列与草地/树冠带的大致分区；部分停车位被乔木完全遮挡，不能据汽车阴影量全宽或指定精确树穴点。场景因此仅做 y60.0～97.8 短段、外缘 x37.05（保守收在现有草地最西界x37.43之前），不碰未见的南端及原磊园北入口。影像版本并非实际拍摄日。

黄线净宽按 112/l 近似地面反投：图像 2500²、焦距1250px，8/5两个短线采样点在 `gym_east_photo_check.py` 中。假设相机眼高1.43–1.70m、水平线1250，间距情景3.70–4.40m；水平线±8px、手动点±4px、眼高4096固定种子敏感性5/50/95分位约3.74/4.05/4.37m，不是测量置信区间。模型取4.2m 黄线间距，旧地图服务路3.807m只作车行中心锚点；不把两侧空地混入黄线内宽。单个树穴约1.5m方形、位置按窗组与路边相对关系估配；仅表示照片中能确认的三株近段树，不宣称现场株位、树种、数量全精确。未证具体车位分隔线不猜画。

## 建模和验证

基线为 [正式 26474e165c36](https://github.com/isarmg/temp/releases/tag/cugb-campus-26474e165c36) 的实际 .blend，SHA-256 `37e47a26508f84eebdedd255b8f53eeb3dfd1d8b00312bbb4f5bf74e45a34bd5`。真实重开显示此前 x20–40、y60–96 多处裸地（Z=-0.02），仅 3.807m 的服务路沥青（Z=0.05），东厅踏步足迹约 X18.45–20.70 / Y64.82–86.92，存在连续铺装缺失。现于已证范围补真实带三个方形穿孔的闭合基层，原沥青保留为来源底层，灰石板与细缝、横向深灰石带、两条黄线、树穴砂土与围石、独立木条中央开孔及少量枝叶、北端近入口一处低绿篱依原照片精修；两端仅短平顺接入旧铺面。原东厅二级踏步保持，铺面接其最低边，不重建整个体育馆或花园。

主装配调用 `refine_gym_east_paving.apply(scene)`，实际 Blender 保存重开 `check(scene)` 检查基层实体、三处真实开口、车行连续地面与侧边保护，原北侧磊园、原服务路中心及草地保持。实景不在模型中作为纹理或图片内容。
