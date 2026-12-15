# 学19楼西侧临中北路车库进、出口

## 证据和范围

- 校方[全景088正面](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820807/imgs/mobile_f.jpg)与[同站右面](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820807/imgs/mobile_r.jpg)是一次拍摄的相邻立方体面，不是两次独立实测。连续的双横梁、暖赭色夹柱和旁边的路牙连接能把两张对齐。北口牌可读“车场出口 / CAR PARK”“禁止驶入 / NO ENTERING”，南口牌可读“入口 / ENTRANCE”，西北柱上“学19楼 19”再次确认楼栋。蓝底牌、红禁入标、实见的数字 5、禁鸣小标、浅色岗亭、内闸杆、入口前减速带与南侧短桩为可编辑物件；模糊小字和被挡的其它标识不补。
- [089附近站点](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820808/imgs/mobile_l.jpg)及原中北路已有几何用于附近位置和方位的旁证，不用于定标车口。原西立面同样把此处保留为待建区。照片中是西向临中北路、北出南入，而非学生南门两侧楼梯。学校[学19楼介绍](https://www.cugb.edu.cn/xyfg2/39118.jhtml)记载负一层服务中心、负二层地下停车场，不提供坡道和连接详图。[学校2023文章](https://www.cugb.edu.cn/xynews/43845.jhtml)提及楼后停车场，但两幅附图不是这两个车口。不可作为几何图证。
- 两个矩形洞口和短斜段采用约3.3米、3.6米净宽和拟合深约3.4米的模型坐标；这些是从实景在原楼体上的投影拟合，不作为实际限宽、限高或 B2 层深。短段深处用暗景封底，不构造停车位、旋转内坡或与南门负一层的室内交通联系。外部前坪吻合场景的现有路缘线，只在有实景车口的楼旁裁短道牙和原人行铺面，车道、慢行线标、其它通道和树木不动。

## 安装与核对

`apply_dorm19_vehicle_entry(scene, parent, layers)` 在中北路北段、学19现有西墙及南门 B 层侧梯生成之后调用；输入是已有的同一 `layers`。在重新打开的主场景上调用 `check_dorm19_vehicle_entry(scene, layers)`。车口、浅景短坡、接路前坪、五金和门牌都是原生对象，门牌字贴到蓝牌外，带有同目录打包字体。原几何保留，停显未证门窗并用可逆差集打开两门和短坡。原人行道和道牙是分离铺片，不能对整对象做布尔；仅停显与转入口交叉的铺片，用同材同高裁片补回交线之外的原路面，关闭对应道路遮罩并暂隐两块 `原路保留` 裁片可原样恢复。旧道路和底板的原始网格不改。

专项检查道路到不同洞口的模型扫掠空间、两洞间通地实柱、浅短坡下方无原面穿盖、在原路边的接缝、人行余段原几何、牌面字/字向与真实字号、开关恢复原墙。北段老验收不删指标：仅对原路东边、人行采样确实被这处车坪替换的点，要求落在新铺面且同轴两侧接路高差小于 4 mm；非该范围原条件不变。模型扫掠和接缝检查不是现场行车、安全或施工认证。

字体是 Noto Sans CJK SC Bold 的最小字形子集，依 SIL Open Font License 1.1 分发；[上游许可](https://github.com/notofonts/noto-cjk/blob/main/Sans/LICENSE)。可用 FontTools 在 noto-cjk Bold TTC 中选 font-number 2，运行 `pyftsubset ... --font-number=2 --text='车场出口禁止驶入CAR PARKNO ENTERINGENTRANCE学19楼5' --output-file=B012VehicleSigns.otf`。照片和裁图只用于对照，不进源码仓库。
