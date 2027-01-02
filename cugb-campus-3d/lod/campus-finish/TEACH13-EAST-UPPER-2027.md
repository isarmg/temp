# B011 教13 东上廊实景补证（East52）
 
## 证据和适用范围
- 2026-11-17 校方秋景原照 [17154949em2p.jpg](https://www.cugb.edu.cn/u/cms/www/202611/17154949em2p.jpg)，1600×1067；EXIF DateTimeOriginal 2026-10-30 08:53:12；SHA256 da869f0845063b1f112b93f80c6288c83ca8a2af6d045154a07e7a1313dbe922。白色砖面、顶部两个圆窗和三个横窗、上三廊背窗及最高无遮栏顶檐清晰可见。
- 独立校方全景东侧064 [f](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820783/imgs/mobile_f.jpg)、[l](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820783/imgs/mobile_l.jpg)、[u](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820783/imgs/mobile_u.jpg)，065 [b](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820784/imgs/mobile_b.jpg)、[u](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820784/imgs/mobile_u.jpg)。校方全景原有8层挑廊与低层入口独立锚定方向；秋景光照右侧投影，与北京十月底08:53早晨东南直射一致；不复制到西面。日期为照片时相，非现场测量。
- 东立面原足迹长约30.497m，通过已注册建筑B011及原八层 z=5.15–27.62m比例标定。圆窗中心 u=2.13/28.43m、z=32.12m、r≈1.12m；三个横窗中心u=5.06/15.26/25.46m。照片比例估设，误差不是设计图精度。顶部连续无遮栏檐约23.8m长与原露台投影2.15m同轴；明确非第九个带栏露台，5底灯无人工发光。
- 上三排已见窗3+4+4处；下五排、第三排左侧遮挡窗保留原模板。未推断内部窗路、隐藏设备、后续改造与其它立面。原屋面3凸件、原八层栏杆、踏步及所有其它构件不改。
 
## 实体与复核
用正式15真实B011片段，315原对象指纹（网格、矩阵、父级、可见性、材质及其它修改器）保留。7个旧上窗模板可逆局部MASK；原网格没有删除。80个新增原生闭合可编辑mesh；真圆窗口周边实体分段并真实凹窗；窗框、梃与台独立。 
独立冷开保存文件SHA256 3bf84c40ce2362c754da1411325f903541d39d3f635d19cfead1e77ea5eff457。新几何跑通28玻璃、16框、10圆窗、8圆环、9墙、4 top-eave support、5灯、4范围外旧件射线。全部原315对象原始指纹一致。旧八廊72锚接/24栏裙/32栏脚/56底灯、原西廊与上西立面、南面、西南圆开口、北门窗与题字、东低檐、北东入口楼梯、原3屋面构件351原生位置/27场景射线/12开敞对照复验均通过。
 
源码入口 apply_teach13_east_upper_2027(scene,layers)；验收 check_teach13_east_upper_2027(scene,layers)。使用已登记 scope-layers.json.gz；正式全校园CI需继续执行原有全部检验。照片不转发、不打包。
