# 教2楼 B009：外西端及其蓝白牌

[校方楼宇档案](https://www.cugb.edu.cn/xyfg2/39112.jhtml)与[修缮竣工报道](https://www.cugb.edu.cn/xynews/43283.jhtml)核实楼栋身份和修缮年代。范围对应原档案 w171762556 的外西边 i10（北端至南端，30.47 m），不是北凹面、角部短返墙、东侧停车区或主入口。

- [013 / 6664905 l](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820732/imgs/mobile_l.jpg) 与 [同站 b](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820732/imgs/mobile_b.jpg) 从西南侧近看，西外墙可见灰石深窗、三排上窗、浅色窗裙、红竖墩、南端较宽的整块红砖、灰黑落水管、红色低窗基座与挑檐。南端砖墩的西面确能读清蓝弧牌「教2楼」与右侧白底数字「2」。
- [012 / 6664906 b](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820731/imgs/mobile_b.jpg) 另一处校园走道遥看同侧，确认西南转角标牌并不在较窄的南返墙；标牌圆徽只保留可见轮廓，下行微字与徽中纹理不乱补。
- [064 / 6664854 l](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820783/imgs/mobile_l.jpg) 与 [同站 b](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820783/imgs/mobile_b.jpg) 从北端回看并确认本面延伸；照片同时拍到的北向牌属于另一个朝向，不复制到西墙或调整已有北凹面。

七窗轴为沿原西边摆放的实拍节奏估配，不声称树后每扇窗逐一看清；低部只补可辨窗块、不加门。楼号牌可在 Blender 改字，沿用项目已经打包的 SIL OFL 替代字体，并不是原牌用的字库。角部屋面和足迹原样，施工精度不由本模型给出。不编辑南面、北凹、东侧停车、地表和树木。

调用 `apply_teach2_west(scene,parent,layers)` 放在教2已有各部件生成后，重开用 `check_teach2_west(scene,layers)`。脚本可在加西墙前的 v52 运行 `check_teach2_west.py -- scope-layers.json.gz --baseline` 验证源入口、朝西活字、旧其它面和东侧停车原对象，不保存整景。

GitHub Release 的精确 v52 试装并重开：34 个网格、2 组已打包活字，21 个上窗点、21 个凸浅窗裙点、6 个低窗点和 5 个真实地面贴合点通过。原 B009 558 个对象、440 条非本面取样与 3 个东侧停车/步道组件不变，场景仍是 46 栋楼。图中素色检视地非场景地表，也未移动树木或停车区域。
