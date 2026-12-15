# B066 · 中北路西向立面

档案 B066/w980542747，原有独立占地约 1640.74m²，既有东区裁剪保留率 100%，离会议中心裁剪线至少约 256.6m。底图旧“锅炉房”仅作旧字段，不被确认或用作本次宽泛命名。2023全景的两处机构标牌能定位，不作为现在的楼名，也未复制字牌。

## 双锚闭合

- **北端**：[078/6664840 的 f 面](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820797/imgs/mobile_f.jpg)实见学19牌及其橙棕西南角，[同站 r 面](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820797/imgs/mobile_r.jpg)是高架走廊后相邻的灰白浅砖体量。两角以原 2500² 正方体面 x≈2390（f）、x≈1180（r）交会 B012 西南角 (147.631,280.255) 与 B066 西北接墙 (141.953,260.583)，机位约 (120.3,271.4)。[092/6664826 b](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820811/imgs/mobile_b.jpg)从学17和东2之间看见同一跨接与灰白西北端，不将连廊、锚点或架空体做成 B066 的新构件。
- **南端**：[081/6664837 f](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820800/imgs/mobile_f.jpg)显示照片右边的南端、西侧连续横窗；[081 r 与 082 l](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820801/imgs/mobile_l.jpg)沿同一斑马线逆看灰白楼与校史馆隔小路相邻，两楼北南顺序证明不是更东的教14或校史馆本身。以 B066 西南角 (142.998,204.311) 、B065 西北角 (140.322,195.684) 为地图锚。
- **近景**：[080/6664838 f](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820799/imgs/mobile_f.jpg)及[同站 l](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820799/imgs/mobile_l.jpg)的格栅、黑框入口、木条雨檐与低台阶，对应 078/081 站所见两个有证据的入口，尺寸/间距是建模近似，不是实测。

## 模型边界

沿西侧面分成北部 5 条独立窗、浅挑板和稀薄银栏；南部 5 条浅窗楣与横窗，近南端夹离散窗。上部浅灰小方砖以 Blender 原生材质平面坐标出格，不嵌照片。地面保留深绿玻璃、黑通檐、通长暖木格栅和两处低门槛。窗跨分配、色值、格栅密度只按上述照片近似，遮挡处不添加独立新门、设施、临时招贴或文字。主体屋顶原世界标高15.24m未改：照片可数首层上五条窗，092b 用邻巷与西北角粗定位估约15–17m，不能从跨度、相机位置不足的图片覆盖既有估高。底沿−0.027m和四点足迹保持；只替换旧西侧示意窗，其他三面和屋顶维持既有示意。未修改学19、校史馆或相邻道路。

`apply_b066_west(scene,parent,layers)` 在原接地过程后运行；`check_b066_west(scene,layers)` 加入重开测试，原 `check_rough_grounding` 不变。
