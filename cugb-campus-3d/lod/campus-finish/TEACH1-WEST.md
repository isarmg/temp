# 教1楼 B007：西短面实景

原 4 点足迹 w171762553 和名义檐高 13.25 m 不变。范围只到西短边 i2，长约 25.04 m；南面与已建的东短面不改，北墙没有独立可辨照片。

- [071 / 6664847 f](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820790/imgs/mobile_f.jpg)·[同站 u](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820790/imgs/mobile_u.jpg) 自西南侧贴近端墙，能辨橙砖竖墩、浅灰突出窗裙、白灰窗扇上亮横梃、底下一排窄横窗、灰绿棚沿、部分下窗菱网。窗牌和树后的出入口无法确认。
- [072 / 6664846 b](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820791/imgs/mobile_b.jpg)·[同站 l](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820791/imgs/mobile_l.jpg) 独立跨路向东偏北看同面。窗轴约七跨、上部约三道可对齐的窗带，西北端相邻矮红墙不混入本楼；底层屋檐下仍有车和树遮挡。构件尺寸、胶缝、棚坡、细支柱位置按视图拟合，在现有檐高内协调，不是现场测绘。
- [学校教1楼档案](https://www.cugb.edu.cn/xyfg2/39111.jhtml)核名和现用单位，页面老照片不用于指定西墙实际入口；未新增门、院牌、园路或树。

合入时在教1原南面和东短面生成后调用 `apply_teach1_west(scene,parent,layers)`，只在原「03 · 西端低精度建筑化留形」所属九个构件上加可关闭的替换遮罩。新西端组件可整体切换，旧构件可恢复，不操作其他立面。全场已有 `check_teaching_1` 可把新集合识别为外接精修，与原东短面同类；`check_teach1_west(scene,layers)` 专项检查上窗、窗裙、矮窗、棚坡及真实地表支柱接触。给未装西墙的 v50 运行 `check_teach1_west.py -- scope-layers.json.gz --baseline` 进行源入口试装，不写回整景。
