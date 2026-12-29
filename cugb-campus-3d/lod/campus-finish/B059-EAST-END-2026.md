# 学2楼 B059 · 东端临中北路外墙

仅补 B059 / w743552440 东外短边 i0，原端点 (113.828,239.402)→(113.132,261.928)，模型长22.537m。正式 scope 排除表未排除 B059。与原北墙、第五批西端短墙、新通道南墙及第六批北夹道独立，保持原楼体、屋顶主体、院地、绿植和既有外门，不复刻临时设施。

- 主证据为[2026年9月学校后勤](https://hqjt.cugb.edu.cn/c/2026-09-04/856787.shtml) [学2原图314450](https://hqjt.cugb.edu.cn/upload/resources/image/2026/09/08/314450.jpg)，实际取得原4032×2688、SHA-256 `0678739b3017af94612bac35e082227c0f2df80e2820a7b8782f4657db786ad5`。图中右长面是北墙（已做），左短面才是东墙；清楚可辨当前暖红外墙、浅灰勒脚、深檐、白色近角落水管、东端部分银白框窗、蓝白楼牌可见数字2；蓝底文字被树遮，不补字。
- [078/b](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820797/imgs/mobile_b.jpg) 从东北方向看学17南侧相邻的学2原北墙、东短墙转角；[079/b](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820798/imgs/mobile_b.jpg) 站在中北路侧、学17在右，树之间看见东墙约三列窗，近北端两列有上下三排，较南端一列上部遮蔽；[079/r](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820798/imgs/mobile_r.jpg) 向南斜看东墙延伸和旧附屋。此处仅用于相对窗列之形和位置，不证明2026每个窗位仍未变。三原生2500²照片实际取得和目检，SHA-256 分别 `1879263887fb9bee20200ad7c61b8c50b19b6a86a4d36c58187955aca7e977b5`、`48f6f24885a4bb34a124712756d6846abfff2a5140cbf5846ec3d46842324aa7`、`446b4d80b380a9df670c5d9184899d751eb8b60d861fbca4ae541e21fa656eae`。不嵌入原图。

原东墙仅加可编辑饰壳、檐边、灰脚、8个按旧图可辨范围估配的窗组（两轴各三排、较南一轴两排），采用2026已见相邻立面银白框风格，遮挡的其余轴不填满。窗宽、深度、沿墙距约8.45/13.10/18.25m、楼牌尺寸和所在高度均为视觉名义估计，不是逐窗实测或现状验收。首层格栅、设备、旧附房、摄像装置、临时车辆、标识小字不做。楼牌为蓝底白区及原照可辨数字2，非复制完整标牌。

Blender4.3.2实测在真实 scope-layers B059 原足迹独立轻量根体上，14组可编辑网格、8窗+4留白实墙+2外界探针通过，原体量签名不变；未打开整校。

集成 `from refine_b059_east import apply_b059_east,check_b059_east`；于原B059各立面完成后调用 `apply_b059_east(scene,parent,data)`，统一读回 `readback["B059_east_end"]=check_b059_east(exterior,layers)`（按实际活动层数据变量）。
