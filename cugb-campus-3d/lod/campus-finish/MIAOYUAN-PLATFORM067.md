# 淼园067 · 实景圆形石坪及两段弧形坐凳
 
[校方2022校园建设处竣工说明](https://xyjs.cugb.edu.cn/c/2022-11-03/766573.shtml)明确淼园重新铺设园路，新增七座高低平台和两条水系。并不据七个数量任意布置其余平台。
 
[067/f](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820786/imgs/mobile_f.jpg)、[067/r](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820786/imgs/mobile_r.jpg)、[067/b](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820786/imgs/mobile_b.jpg)、[067/l](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820786/imgs/mobile_l.jpg)四面同站可见一块浅灰石坪的弧形外缘，两处分段暖木灰石座，南侧明确是教2楼北墙。068独立相邻站同园看到另一平台；本批不将其画作同一平台。
 
校方全景入口 https://www.cugb.edu.cn/pano/qjxy/b/ 的 HTML jsonData sandBox 原平面图标记对应067 id6664851，ath=.345,atv=-.027，北向参数16.31°，原19055×12559图1250px等比复核图上标点为(1056.25,378.18)，沿 verified-building-names.json 七锚仿射逆映射得模型站位(428.18,234.71)，站图误差约数米，仅模型估配。067u不参与。四个实际地面取点按850px缩略图、90°立方体面水平焦距425、眼高假定1.65m估算，前/后/左/右半径约6.8/5.0/4.8/6.5m；从站位偏移0.85m右、0.9m前，椭圆半轴5.65/5.90m，名义面积104.7m²。真实几何不可从未测地形推成工程尺寸。
 
校核原 w437945145 绿地边界、B009北墙、原路，平台不占原066廊架和教1南侧北径；按当前正式 landscape 随机种子及输入重算的近旁树位(422.472,234.083)、树干半径.319m位于拟定外缘之外，不动原树。原照片可见北边窄黑水带，但全程界线/连通未核，暂不造该水系。平台面层与草地接触，灰石板单连续闭合体、两条曲线石座与两条暖木座面为分材质可编辑网格，未引入外部纹理。
 
SHA256: 067/f 0c4f4454518ff9c2476e6a533a7a9837dc4f30a14680f6e189e9ff8c769c46d7；067/r 148c0aa4b8847793ce972909f2911b4c6e7b1948a9b54d3f80dc743131daacad；067/b 6564edc12a1bb34c7a5ca204cd2ae8dc91d2d7ca63458ddd73624bbeec641f1d；067/l 518dcf13be8b67580ab913eaeabfe8f15abcc06b05978da5fe8d501a883127cf；全景HTML 56eca574e11b234e6a87c140136902ddb3c618c7e826b9ff767e5006cb6d8838。
 
集成在 apply_miaoyuan_pergola(scene,parent,data) 后调用 apply_miaoyuan_platform067(scene,data)。check_miaoyuan_platform067(scene,layers) 验3闭合实体、36内部、12外部、2座面，实际Blender4.3.2轻量测试通过；真实正式图层加模拟原草坪，完整校园由主装配统一检查。
