# B009 教2楼 · 淼园侧北凹面

- [校方教2楼档案](https://www.cugb.edu.cn/xyfg2/39112.jhtml)支持楼名与学院，不单独拿作北立面证据。校方校园全景 [068/6664850 b](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820771/imgs/mobile_b.jpg) 和 [067/6664851 b](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820772/imgs/mobile_b.jpg)、[同站 l](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820772/imgs/mobile_l.jpg)在淼园南缘分别看见教2北侧两向相对的凸翼、回缩的中央墙，以及花园短石沿、树行。两侧短翼共同锁定凹面，而不是把整条森园北侧的旧教1或教3南门复制过去。
- 证据图可辨：深灰分块勒脚、暖红首层、上三排深框玻璃与浅米灰成对格、间隔的红竖肋、上下层之间浅色削角窗裙、通长腰线、挑檐及暗落水管。把这些重复构造布置在已有约 68.73 m 的北凹线（西端 367.338/207.088 至东端 436.032/209.303）；18个窗轴是从两机位可见节奏拟合的建模数，树后遮挡窗不能逐个确认。使用四排窗，不做南主门式的门廊、不猜北门牌及室内；足迹、屋顶和其他侧、朝北的短翼均未变。尺寸和材料色来自视觉估设，不是测绘或实测。
- 图像光影、树木和人物没做贴图，也不随源码发布。窗洞止口为独立薄构件接在原墙，未在主体打孔，无外部纹理依赖。

构建方法为 `apply_teach2_north(scene,parent,layers)`；重开运行 `check_teach2_north(scene,layers)`。新增对象以 `B009北凹面全景实证` 标记，不计作东折角补件。

以 v37 delivery-ready 为基底，Blender 4.3.2 重开：459 个可编辑网格；144 次玻璃、72 次竖框、36 次窗裙、18 次凹面旧墙贴合、7 次短翼/屋顶范围外检查全部通过。所有旧对象的顶点数和位置相同。未随此组件实渲全场。
