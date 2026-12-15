# 教11测试楼：东立面南端（B025 / w338591561）

本轮不是复制旧通用窗，只改东向立面南端约16 m × 9.2 m。它是测试楼，校方活动称此处为“南门”；校方全景原配平面图中，门落在**面东墙的南端**，另一路朝南的长墙/西翼未改。本轮三层可见，非整栋完成。

## 证据和建模

- [校方全景](https://www.cugb.edu.cn/pano/qjxy/b/) 037/6664881 店面热点名“教11楼”。[037/b门前正视](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820756/imgs/mobile_b.jpg) 显示材院门楣、门右竖牌、旧茶色玻璃、灰石三踏面、浅米墙与层间双棕线、门北连续护网、落水管和可见两处外机。两条关键字号是可编辑文字，不把图贴到墙上。
- [036/l斜向连续立面](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820755/imgs/mobile_l.jpg) 及 [036/b](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820755/imgs/mobile_b.jpg) 交叉对上门居南、同一树干与褐色腰线、门北窗口和护网；站位向北移后门仍处最南侧。不是以中间树遮住的教5楼窗替代教11。
- [校方全景原配平面图](https://www.cugb.edu.cn/pano/qjxy/b/assets/60ajkOumea7/image/38117b200893ff3db6966390bc5f11cav5.jpg) 显示材院与能源学院楼名和 L 形足迹，与站位035、036、037和学校东门/教5/教10交叉识别；原图非测绘走线。
- [校方2023校园新闻](https://www.cugb.edu.cn/xynews/44458.jhtml) 与 [2027招章附页](https://bm.cugb.edu.cn/yjsyzsb/upload/resources/file/2026/11/27/320665.pdf#page=10) 证实两学院同时在测试楼。同文并不能证实窗/门尺寸；2023全景可读的小“入口”牌也独立保留。
- 旧拟配门在东立面中北（从北端沿墙约11.3–16.2 m）与037/036门在南端的指向不符，未在旧位置看到同类门。旧13件只用可逆遮罩停显，未删除数据；此前近北低窗、未辨牌底和原低部墙脚边留存。四轴三排的12片旧窗平面也只停显；原其余窗口、其余面、屋顶、建筑占地/标高、树、道路不动。
- 新门为前庭外观和浅闭合视深，不建内室。新增四轴三排的12个打开窗龛、真实细杆菱网和层间灰褐颜色。尺寸和位置按底图边线与视角估配，不是测绘数据。竖红墙字和其它小牌模糊、树遮高层不补。上部浅色窗帘玻璃和浅灰步阶提供照片对应的材质而不是粘贴参考照。

## 重建与核验

`apply_teach11_southeast(scene,parent,full_layers)` 在 v58 B025 原模块之后；可按需调用 `check_teach11_southeast(scene,full_layers,scope_layers)` 实际重开。两把浅凹使用一个可编辑刀对象；改前几何仍可用关闭旧门/示意门窗两个局部遮罩、两浅凹布尔，再隐藏新部件集合复原。两份开放许可 Noto CJK 字库的 SC 字形子集嵌入 Blender，对应生成脚本与 OFL 一同提交。可编辑招牌用保守近似字形，不伪称原书法字体。仅模型与可复现源码，不把全景原图复制进仓库。
