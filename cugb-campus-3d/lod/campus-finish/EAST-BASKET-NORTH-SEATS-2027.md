# 东篮球场东缘北排连续座阶（独立新全景确认）

第21已按2024–25官方照片建东边南排y57–75的18m保守座阶，原十球场红绿面、20篮架及用户原排除范围不变。新发现独立校方篮球场全景编号10221976、material69255120（内置createDate=1698813448，2023-11-01上传元数据而非拍摄日期），以前证据文档尚未使用。该全景明确东侧并非仅南排有座阶：从老段向北连续跨过两排之间，形体与旧浅灰三段横截面相同。

## 证据及尺度界限
- [学校全景](https://www.cugb.edu.cn/pano/qjxy/b/) 原内置marker中篮球场定位经现有校园地标仿射拟合约(314.59,53.50)m，非测站实测点。场地十球场已独立GIS配准。
- [10221976/l，实取2500²原图](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/69255120/imgs/mobile_l.jpg) SHA256 `3645eae1e797fac3ef4bcc901e426e51e327334a5f6dd280806ac688f8773b18`：教五楼西侧、东足球训练白墙与最东列篮球蓝架、红中圆/罚球区均为方向锚。完整图中左至右约x260—1550像素有连续灰阶，中部两排篮架之间也有连续灰阶，清楚辨识并非一段单独座凳。北端靠小白屋；南端向九宫训练墙方向。旧第21的实见中央座阶与新图同色同阶。两端均不外推，亦不制作小白屋、围网及临时活动物。
- 同站 [b](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/69255120/imgs/mobile_b.jpg) SHA `6957f4e84166a60e73d81e09889d61a58fad616730ea44be51beab2ad4db9dbd`、[f](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/69255120/imgs/mobile_f.jpg) SHA `4d33919e76e67db52c64dea88ee6b84f792dc2f4ddef779c29b9a512ab49ccd6`、[r](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/69255120/imgs/mobile_r.jpg) SHA `5bc270482114797138f22a1aea718b930e8b91e2a184f3670d66fed93f645972` 用来辨别东/西与场列，非独立机位。
- [2025-05-15东操场活动（2025-10-31后发报道）](https://ltx.cugb.edu.cn/c/2025-10-31/837828.shtml) [287045照片](https://ltx.cugb.edu.cn/upload/resources/image/2025/10/31/287045_700x700.png)与第21已核照片显示旧南段、相同弯树干与低阶，与新全景同一构造的独立时相，而不能单靠此次活动证明完整北段。
- [Esri当前z19 row198504 col431583](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/19/198504/431583) SHA `07a8443b22f5d3a46581ea16eb369ed6b263bf9801b4244b811786bd3cad06d4`，[49999同片](https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/49999/19/198504/431583) SHA `f0a734da865e33f43bd97d05d673dfd61216d028be44413ea3ee22bbd0b2daad`。配准项目UTM原点（443707.894406,4426706.448431）后，当前少叶影像x370/y86–108、49999 x371/y70–88局部可辨浅色线状边缘。树冠及阴影遮挡，不以航片断定剖面、坐标精度或完整北端；发布版号不等于拍摄日期。
 
几何：沿第21已有w171762250东边斜线，直接与真实旧座阶y75八个截面顶点共同配准，不动旧18m，北向续至y94，长度19m、深1.12m、三阶顶高0.23/0.50/0.72m均沿用旧真实视觉模型断面，比场面0.15高，不作为现场实测或承载认证。旧南北合计37m。为避免树影下不清楚的北端，保守不延伸至北白房或端部。没有恢复围栏，原球场范围、树、地表和道路不动。

入口 apply_east_basket_north_seats_2027(scene,layers)、check_east_basket_north_seats_2027(scene,layers)，在原十球场和第21之后。新闭合实体网格沿旧座阶材质连续；旧座阶、旧球场面、原场地全部独立可核。所有照片只判读，不分发或作纹理。

## 实体实测与保存重开

由根已核SHA正式第11真实整校场景选择性追加十场铺面和篮架、B006、原地表等相关真实对象，重放第21原源、先完整通过原十场及旧座阶验收。实际1041个原件施工前后的网格坐标、面环、材质、父级/变换/显隐/修改器签名全部一致；新1个正体积10.911m³闭合网格，228个三阶实际射线、6个两边接缝高度、27个场内外控点全部通过。旧十场3986.7㎡、20篮架、50地面射线及第21的216原阶/27外围控制原样继续通过。独立新Blender进程冷重开实际candidate完全同值通过。保存文件SHA256 `daa2b41ff46c152a136b3ba1480046ae49c66f3849374680845f1b9fb7fb5985`，整校最终统一合并由根执行。
