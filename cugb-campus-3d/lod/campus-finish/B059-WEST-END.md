# 学2楼 B059 西端短墙

该补件与[北立面](B059-NORTH-2026.md)、[新通道南侧相关墙面](EAST-PAIR-2026.md)独立，仅西端短边 i4。从 (58.333,260.257) 向 (58.794,245.18) 约15.084 m，保持既有 9.8 m 模型檐高、原足迹、楼身网格与楼层，不改原北门、南立面、东西新通道、屋顶主体和地面。

## 室外实景

- [校方094/b](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820813/imgs/mobile_b.jpg) 从西北侧近看，西短墙是中性灰米色大面，靠中部略偏南有上下两个竖向窗区及灰色窗间墙；檐下连续、东北侧北墙为暖砖，北角落水管明确。同一原建筑位于学17相对侧。原2500×2500 SHA-256 `6ffb8cf4a66650dee89fc26b568e941db97625ec17fb1484a0582211f4dc7b49`。
- [校方097/f](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820816/imgs/mobile_f.jpg) 远一点的西南视角，画面最左侧可辨同一旧灰墙端、窗区、旧外平台及邻侧绿化。与094/b不是同一机位旋转。原图2500×2500 SHA-256 `7820f6b1fceba6c5d45c4e650b23b95fedb76db048c5d2957daee3dbfb7da142`。旧全景中的设备平台、旧箱体、线缆、桶、附近平房均不建，因为2026改造已经改变部分设施。
- [2026年9月校方后勤改造原文](https://hqjt.cugb.edu.cn/c/2026-09-04/856787.shtml)说明学2楼改造、东1东2周边拆除平房并新建步道及绿地。[学2照片314450](https://hqjt.cugb.edu.cn/upload/resources/image/2026/09/08/314450.jpg) 与 [新通道314475](https://hqjt.cugb.edu.cn/upload/resources/image/2026/09/08/314475.jpg) 均实读，确认当前北/南暖红新墙、白框玻璃、浅灰勒脚及深檐边，但均未直接展示西短墙。分别4032×2688和6000×4000，SHA-256 `0678739b3017af94612bac35e082227c0f2df80e2820a7b8782f4657db786ad5`、`c056f927cf4f6500409f6ea6af9681c5e539d7327045417af08508dfa0124ed3`。不把2026别的朝向当西端的新照片，也不证明西端改造后的灰米色是否保留。

西端饰壳用旧实拍灰米色估配且单独可编辑，中部上下两组银白分窗及灰色窗间嵌面仅为观察拟合；门、低处小窗及室外设施现状缺乏同位置2026证据，保留未知。不复制现有北/南的整排窗，也不从树后外推门洞和实际内部功能。新件只增加真实网格，保留根体量。原照不打包。

Blender4.3.2使用仓库真实 Front/Batches/attach 等函数、真实 scope-layers B059 足迹和轻量独立局部体块运行成功，12个可编辑新增网格、6窗+9实墙+2范围外探针通过；未再次打开整校，等统一装配。

集成 `from refine_b059_west import apply_b059_west,check_b059_west`；在 `apply_b059_north` 后调用 `apply_b059_west(scene,parent,data)`，统一回读增加 `readback["B059_west_end"]=check_b059_west(exterior,layers)`（实际层数据变量）。
