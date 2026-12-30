# 淼园068、069：异形石坪、弧折座与曲缘景石花坛

本批新增两个可区分的园林实体，不复刻067的圆石坪或066的折廊。

- 068定位于校方导览站6664850（材质63820787），四面原生2500²照片 [f](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820787/imgs/mobile_f.jpg)、[r](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820787/imgs/mobile_r.jpg)、[b](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820787/imgs/mobile_b.jpg)、[l](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820787/imgs/mobile_l.jpg)共同显示教2楼北墙前的不规则连续石坪、后侧一段暖棕压面的弧折石凳、与之相接的深色槽边，入口前侧的树荫及岔路为开放形态。与067的两段弧座明显不同。
- 069定位于站6664849（材质63820788），[f](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820788/imgs/mobile_f.jpg)、[l](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820788/imgs/mobile_l.jpg)清楚显示低矮灰石弧壁、浅色压顶、花坛、黄褐色多尖峰景石及近侧弧道，独立机位 [070/b](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820789/imgs/mobile_b.jpg)、[070/l](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820789/imgs/mobile_l.jpg) 从北缘步道回望可见弧形石坛继续延伸。不是原现场测量；完整圆形仅为弧线拟合的模型估形，不将其当作精确施工边界。
- [学校建设处2022年竣工说明](https://xyjs.cugb.edu.cn/c/2022-11-03/766573.shtml)确认改造新增7个不同高低平台及两条水系；本批只从直接可见局部重建水槽黑石底和双侧压边，**不**填造未确认的连通水系、深度、流向和当前水位。

## 定位与近似尺寸

正式[导览HTML](https://www.cugb.edu.cn/pano/qjxy/b/) sandBox 的068 marker `ath=.323,atv=-.023,north=325.51°`；069 `ath=.309,atv=-.049,north=-126.61°`。原19055×12559平面图等比到1250px，横纵标记系数均为1250，沿 `verified-building-names.json` 七锚仿射逆变换，得068站位(401.12788,228.13366)、069(383.13468,259.34027)。七锚残差最高约6.1px，不能当测绘定位。

把四个地面向立方体面以90°、焦距1250px、初始眼高1.65m正交重投影，等比例按1.45m眼高缩放保守取值。068从投影地面铺石草边以及凳脚地面交界取19个边界点，石坪名义面积87.0m²；相邻实见槽宽约0.57m，凳座约0.38m高于石坪。将站位微调(3.0,4.5)m以避开原模型非实测的树干行，仍落在拟合误差范围内及原草地边界内；不移动既有树或道路。

069从相机侧可见石壁底部五像素点 (205,325),(320,419),(400,426),(519,360),(543,273)（重投影缩略图1000²，中心500，30px/m）最小二乘拟合圆心局部(-4.3358,8.2943)m、半径5.95m；按1.45m眼高缩至5.24m。位置(1.35,-1.0)m小幅微调避开原树。坛壁高约0.4m；近侧实见铺路只建143°弧段。尖峰景石多面轮廓约3m相对种植土高，植物表现仅为可见近侧的低花层，不声称具体物种、株数、石材类别和未见远侧细节。全部为可编辑独立网格，无外部照片贴图。

## 原生图像证据 SHA256

- 068/f `cede7c132473a866092026afd82260f5d80de73105411af5fef7b56d97a0a02d`
- 068/r `64333281cf42c1ddee7db98011086b60c144ce94ae200fbdf1cf1b6149a4c9b4`
- 068/b `8715943b18a08ea5e892ac954a992fc32637ecf9f5a098a328d591309ebb0f14`
- 068/l `a9583b0cccb34ebdea6e42ff4c5f2df978815c2d76cb935081bafc7e8187a21f`
- 069/f `2e73fc1f99eaca34448922df0fc8c668f38bd45beafdf012cd9bdcfefe21444d`
- 069/l `52355dfaf0770b7469f324f4041afd4f5522446e853a115e263c9c612dc51111`
- 070/b `0e9e1ef120e69a9449cbc9a39d629d897920d1c2635fe5679579b710a0cf3b3a`
- 070/l `65aba48a0a0d06450957d1dc2ea1f8231da79fdc90997da0e703ed00e0ae198a`
- 导览HTML `56eca574e11b234e6a87c140136902ddb3c618c7e826b9ff767e5006cb6d8838`

## 接入

在 `apply_miaoyuan_platform067(scene,data)` 之后调用 `apply_miaoyuan_platform068(scene,data)` 和 `apply_miaoyuan_rock069(scene,data)`；验证入口 `check_miaoyuan_platform068(exterior,active_layers)`、`check_miaoyuan_rock069(exterior,active_layers)`。不修改原模型或旧验证脚本。
