# 学19楼 B012：东长墙上段双联灰窗

## 可复核的方向依据

- 学校 [072 / 6664846 r](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820791/imgs/mobile_r.jpg) 从东侧远望，[073 / 6664845 l](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820792/imgs/mobile_l.jpg) 与 [073 / 6664845 u](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820792/imgs/mobile_u.jpg) 从更靠西一处同路观看，下部受近楼/树遮挡；以辨认的南端暖橙墙、每个暖砖竖墩之间的一双白框封窗、成对窗之间的深细竖肋和灰色凸带为准。这里的深灰是实体封窗外壁，不是从学17或学19现有外西复制。
- [题为学19楼的冬季照片](https://yz.kaoyan.com/cugb/zixun/13/378339/index_13.html)（[原图](https://docs.kaoyan.com/jpg/01/1213cd796f9c1dd2.jpg)，2012年1月发表，拍摄日期未标）从北偏东视角：宽面通往原北翼蓝灰玻璃幕墙。用上部透视校正核对北半部的双联分隔、北端宽列与大致窗带，不把照片施工围墙、背街近地设施、反光或历史窗下环境当现在。
- [074 / 6664844 f](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820793/imgs/mobile_f.jpg) 从东偏南近看，柳枝后可见暖橙砖墙的旧架空转角。近地信息依已有学校全景 [076/f](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820795/imgs/mobile_f.jpg) 和用户现场指正维持原两段实开洞加独立柱；本批不动近地层或内部，不添加商铺、标识、台阶、门和坡。
- [学校楼宇档案](https://www.cugb.edu.cn/xyfg2/39118.jhtml) 用于学校核名。既有 OSM 高度 44.75 m 不变，效果图里的 10 道上部窗带不代表校方登记楼层。

只做原足迹边 i4，宽 44.993 m，标高 13.65–44.75 m。六组双联深灰凸窗、北端一组宽窗、橙砖竖墩和成对的细灰竖肋有造型依据；13.65 m 以下没有新面。逐格宽度、出深、细窗分扇与颜色是实拍近似，并非施工尺寸。稀疏外机分布在现代全景可辨的南半，北半不以旧照虚构设备。

应用 `apply_dorm19_east(scene,parent,layers)`，在学19南庭、架空、过梁、北街和西外墙之后。只停显东长墙上段 120 个老示意四边面，旧对象、旧遮罩和 Boolean 刀体不编辑。要看旧版只关闭新集合与旧示意窗的东侧上段专用遮罩。仓库不复制参考媒体，只保存生成程序。

检查 `check_dorm19_east(scene,layers)`。入门检查含 52 个高窗、52 根上亮横梃、48 个砖墩退台探点、双侧 80 根双向贯通射线与六根柱脚；主装配还有真实地表交接和 535 个其它面及东面下部不变射线。对未加东墙的 v50 使用 `check_dorm19_east.py -- 路径/scope-layers.json.gz --baseline` 可测试同一生成入口、不保存整景。须保留旧北街、外西、过梁和通廊验收结果。
