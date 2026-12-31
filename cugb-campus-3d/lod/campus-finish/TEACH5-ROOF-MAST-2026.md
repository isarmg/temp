# B006 教5楼北退段屋面：两处清晰外观

2026-04-18 世界地球日活动在东门内广场举行，[校方报道](https://www.cugb.edu.cn/xynews/51076.jhtml) 的[原照](https://www.cugb.edu.cn/u/cms/www/202604/20172532zp3x.jpg) 为3000×2000。雕像及教5中央东墙是唯一定位锚，画面右侧（北）翼前的退段屋面上方可辨额外灰色细直杆及四根主横杆，邻近内折角可辨浅白圆形外观和深色圆面；不是已建中央旗杆，也不是上批两圆一方的大屋面体量。仅表现清楚外形，不推断杆用途或圆形构造是什么设备。

[学校全景 060/f](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820779/imgs/mobile_f.jpg) 及[独立机位 061/f](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820780/imgs/mobile_f.jpg) 同时显示北退段低檐与细直杆、横杆。另一更近的[063/f](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820782/imgs/mobile_f.jpg) 交叉核对北折角的浅白圆形外观；近镜头截去细杆上端，不据该图猜其尺寸。独立时间的照片均支持同一退段位置。2025-03-17正面图北部被树枝挡住，不作为杆数量证据。

以原B006尺度和退段 [24.94,32.10]×[-16.75,-1.30] 定位：2026原图中退段近边投影x约2659–2925，细杆约2842；060/061两机位分别约1171、1039像素，与原退段足迹同位。考虑透视、檐边遮挡，杆局部轴估配x29.65、d−3.30，白色外形x31.42、d−1.92。依据照片可见杆高与3.49m楼层带比值，杆高取4.30m、四主横杆宽约0.87–1.39m；均是视觉估配，不是实测、设备规格或结构设计。细杆固定脚、线缆、细支杆及不能辨认的功能零件不猜补。

四件独立可编辑网格只位于北退段原屋面：灰色细直杆、四横杆一组、浅白圆形轮廓与独立深灰面。保留原屋顶、既有旗杆、两圆一方、北/南端墙、道路与建筑。没有原图贴图或外部素材。

SHA256：2026原照 d169852f649937f3e1111e8f88e57203b1f881db7de5e0b877476cdc521de024；060/f cdd8ec35c465dfeb749bbf41091522e47c5a0b328ae0d57f6c2fbc1adca91be5；061/f 72466cad74f1c3ceb14f8a593be85652871d08626b221580b03f3ec172a81468；063/f f27c0272b6175cec9c257189e072b2733bbd6652e62a0e6c6d8be99e06b46ba0。

接口 apply_teach5_roof_mast(scene,data) 紧随现有 apply_teach5_roof(scene,data)；独立重开 check_teach5_roof_mast(scene,data) 核验每个实体顶点由原北退段屋顶支承、闭合边、最高点、四网格；原屋面检查保持。
