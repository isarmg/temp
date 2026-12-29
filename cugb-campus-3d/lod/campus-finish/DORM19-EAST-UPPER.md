# 学19楼 · 东外长墙上部封窗与凸阳台

**仅 B012 / OSM w244249222 的真实东外墙 i4。** 其原端点为 (226.974,326.988) 到 (227.915,282.005)，约 44.99 m；原楼顶 44.75 m、12点足迹、东侧贯通架空洞和旧低墙保持。非整栋补猜。

- [考研网冬季原图](https://cdn1.kybimg.com/docs/jpg/01/1213cd796f9c1dd2.jpg) / [原图组](https://yz.kaoyan.com/cugb/zixun/13/378339/index_13.html) 实际下载600×450原图并目视，SHA-256 `d7fc6158000fcf78d16178e8b391a5ac978403c728d5fd2b35d9331ecb08255b`。图左的大面，靠成府路转角与右侧两片玻璃翼相接，可辨连续的深灰凸窗裙、浅色分窗框、赭砖窄竖墩、每隔一列的浅灰细肋。近北端一跨更宽。斜投影、反光和树枝使远端数列不十分清楚；采用约12普通跨+1宽端跨、9个上部窗带的观察估配，不认作实测开口数、楼层数或现状竣工图。
- [校方全景089/l](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820808/imgs/mobile_l.jpg)，原件 SHA-256 `69265c1d38941e8f91cbe1cb3934bb508e7615c9785bf3eb224b642c3dc1d410` 实读、辨北面玻璃翼及暖砖和深灰封窗连接，仅用于定位和材质复核；该视角被楼挡，不独立验证东墙每个窗。
- [075/b](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820794/imgs/mobile_b.jpg)，原件 SHA-256 `cfd790bedac1a75c55903de1eac47786725bfdfce20b02f6bb6173a5c40582b4`，实读只证另一侧近地的橙色墙和开洞。因此不从南院窗带复制到东外墙，不从冬图臆造地面、门洞、坡道和灯。楼名以[校方档案](https://www.cugb.edu.cn/xyfg2/39118.jhtml)为准。
- 独立可编辑几何，高段暖砖基墙、逐跨逐排凸窗背/承板/窗裙/上压边、蓝灰分窗、浅色细肋、暖赭砖墩及顶缘。Z≥15.8m，局部可逆遮罩仅旧 i4 上部示意窗。现有根体量、低位、南庭、原东西穿堂与北街玻璃翼均不编辑。窗台、深度、进深及分窗变化均为造型估计；不复制原照片。

集成：`from refine_dorm19_east_upper import apply_dorm19_east_upper,check_dorm19_east_upper`；在原 `apply_dorm19_west` 后调用 `apply_dorm19_east_upper(scene,parent,data)`；统一回读增加 `readback["B012_east_upper"]=check_dorm19_east_upper(exterior,layers)`，使用当前实际层数据变量。在统一装配中验证39组玻璃射线、16处低位无新增物探针，并保留旧根几何签名。当前环境在原始照片读取后重连，尚未运行实际 Blender，等待根统一装配。
