# 学17楼 B021｜西南灰塔 i7 / i8

本次独立精修连续折角玻璃、金属窗裙、两段双层细竖格栅及侧翼独立窄窗。原底层深石、玻璃、踏步均保留；i6/i9 暖赭回墙、楼牌和街面没改，不影响前三份分立墙面模块。

- [094 校方全景右面](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820813/imgs/mobile_r.jpg) 近景可辨分开的转角玻璃、金属横肋、细格栅和三列窄窗；同机位上面用来复核折角深度。
- [096 右面](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820815/imgs/mobile_r.jpg) 和 [097 左面](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820816/imgs/mobile_l.jpg) 两机位确认灰塔比两翼低，并露出天台护边。42.05m 是相对层位估值，护边材质和后方真实构造未测。车辆遮挡门前，原底层台阶不作已验收。
- 原主体数据不切毁，只对 i7/i8 相交的角部上段添加可逆布尔切体，刀体为隐藏线框，不参与渲染。关闭修改器，原整平顶恢复。本轮不处理其他屋面。

集成调用 apply_dorm17_southwest(scene,parent,data)，专项调用 check_dorm17_southwest(exterior,layers)。独立构建用 refine_dorm17_southwest.py，参数为 scope_layers.json.gz、输出 blend；独立校验用 check_dorm17_southwest.py，依次传基线 blend、改后 blend、scope_layers.json.gz、输出图片目录。
