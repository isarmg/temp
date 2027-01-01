# 森园南侧固定连贯石缘与双转角

## 实景与位置
校方全景原图（多站点、非四独立时相）:
- [011/r](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820730/imgs/mobile_r.jpg)，SHA256 `af949d2e3f66d72e36451ae5b1f464a5d19913405c4cebe5e4be5a8dda4428ed`：砥砺大石前浅灰连续石缘、西南弧转角，实际车道和草地交界。
- [012/b](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820731/imgs/mobile_b.jpg)，SHA256 `6cb74c424519ba271d05fc22b9e2c7e372efdbddc29f4da2649d9219ef994ddf`：蓝色森园园牌前沿南边界，固定连续窄石缘。
- [012/r](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820731/imgs/mobile_r.jpg)，SHA256 `e3df18f0ebabe4a627e75098d82ce75dba7366d0163db94f713f433dd44cb2e3`：对着图书馆，右前景石缘完整可见。
- [013/b](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820732/imgs/mobile_b.jpg)，SHA256 `bf69880845f6dc9ef7655c2ba3bbb8ddcb72f65c9d4471d991dd9ac47ae9fdb9`：森园东南末端，教1方向花坛角与石缘。2026历史航片支持同一约41.57×46.88m绿地大范围，狭窄石缘没有独立辨认能力；不声称测得2026边缘尺寸。

原全校模型 `小花园 · 原边界草皮` 4个世界点，南侧SW(300.958,171.091) SE(342.523,171.607)，南边41.568m，西东长边46.88m；实景多视角支持南侧连贯边界及两端短返回。新增一条连续流形网格，南侧长度41.57m、西返回8m、东返回5m，外轮廓随原斜轴，无整个园区外围推定；圆弧半径0.46m、宽0.14m、顶世界z0.105（地表-0.02, 草皮+0.024），属视觉尺度估计。保留原草地、实际树干、地面，不建季节花卉和单块碎砖；仅在石缘内遮住极窄原草皮边界。

## 真实夹具
从第八全场 `eighth-combined.blend` SHA256 `e925f11161d4a67b7d5d7f29a7da6d0137fb390716c413c71cf2de390041d61b` 选取森园、真实绿地/道路、完整合并自然树干、OSM校园地表和既有地标；实际前置多点射线显示原草地边缘内0.06m即草面z.024、外0.06m即地形z-.02，未建石缘。新增网格闭合、旧实体签名不变；检查两侧通行地面和实际根枝碰撞，无改动旧道路树木。接口 `apply(scene)`、`check(scene)`。

Blender 4.3.2 实际应用：1156 原地承托/两侧范围探针，1445 新石缘和两侧通行探针、3 原网格世界签名全通过。候选文件SHA256 `a4433ad4914eefb01c7e47c8629dc18e7bf53c6fe033b927723d6e27c700c9a6`，保存后独立重新打开，1445探针重复通过。未另做慢渲，完整全校集成由主代理执行。
