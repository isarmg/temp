# 学17西北转弯连接北院 · 灰石铺面

## 校方实景与范围
校方 [095/r](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820814/imgs/mobile_r.jpg) 自西路向北见同一学17西长墙、圆角草坪、浅灰错缝石板和北界停车车辆，石路延至北端转弯；另一站 [091/b](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820810/imgs/mobile_b.jpg) 自北院见北界砖墙与石铺停车通路，[091/f](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820810/imgs/mobile_f.jpg) 同站看到北侧入口与灰石坪。三张原件实取2500×2500并目检；SHA256分别为 6eb31fe9356ed06bd7107bf9b177b047cc66b6485b985003420bc5fd69c01ffc、536fb2d8ec1dac120b71e4957380d3cbf70c51d8b19c67126da6b69030505e63、995995d41ac0b6d23d74d19937098fac2fd0194f3b623a7023cd9528671e1b39。停车车辆遮挡的部分不推测真实停车位、车道宽、墙边岛或路缘标线，不加入未核对的黄线。原照片不上仓。

正式 [cugb-campus-5403110f65ac](https://github.com/isarmg/temp/releases/tag/cugb-campus-5403110f65ac) 实际对象对应：西侧原石路最大Y314.850006、北院原石铺最小X48.5，旧道路真实最高Z0.0522000007m。中间原w544569993弯道沥青底仍在。只沿原GIS沥青轮廓（约109.45平方米）在Y≥314.85、X≤48.5的局部裁取新石面，西路接首将旧路外侧草缘向西3mm保留原西路接头的较宽石面并在Y316.05前渐收回既有5m道路轮廓，因此新增总面积110.4024㎡。这是模型轮廓，不是实际测绘、停车场范围或实际道路净宽。新面顶0.0527m，低于任何旧草坪、石缘或楼梯；北院旧面与新面标高仅差0.5mm，西路端严格一致。原道路、北院、草地、所有建筑及原模型材质均保留。新网格单闭合实体，复用已建北院真实灰矩形砖着色，非新增假实体砖缝。

## 实际Blender4.3.2验收
实际选择导入正式15对象128个，其中125网格，包含原B021、学17各路面/草坪、B027原父对象；未替换原对象。新增前24处实际场景射线均命中原w544569993沥青；新增后39处全夹具射线覆盖新铺面、两端西路/北院旧链接、小楔形与原草坪，7处新面范围外负例。旧路原24处网格BVH仍命中旧面。125个原网格坐标、拓扑、世界矩阵、材质及显隐指纹不变 283a26a3bbbee9a778cf6ac9ad2afe6664645900c9d9120d85a27e1a1700971f。旧北院441内+138外+13接缝、旧东北前庭28内+7外、旧北草带10探针、旧西草与灯11探针、旧西路15探针全部前后与冷重开一致。真实新增文件SHA256 d5e5e256ed0a5412e4d5c15f46a2b91b596694b208b978a961d8f7172bc32982。局部验收并非整校发布。

模块入口 from dorm17_nw_turn import apply as apply_dorm17_nw_turn，置于 apply_dorm17_west_path(scene,data) 之后（原北院已构建）；回读 from dorm17_nw_turn import check as check_dorm17_nw_turn，readback["dorm17_nw_turn"]=check_dorm17_nw_turn(exterior,active_layers)。与教餐到学17南接头Y271.6–280完全不重叠；不涉及B027新立面。
