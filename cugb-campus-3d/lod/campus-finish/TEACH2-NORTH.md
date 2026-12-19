# B009 教2楼 · 淼园侧北凹面

- [校方教2楼档案](https://www.cugb.edu.cn/xyfg2/39112.jhtml)支持楼名与学院，不单独拿作北立面证据。校方校园全景 [068/6664850 b](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820787/imgs/mobile_b.jpg) 和 [067/6664851 b](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820786/imgs/mobile_b.jpg)、[同站 l](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820786/imgs/mobile_l.jpg)在淼园南缘分别看见教2北侧两向相对的凸翼、回缩的中央墙，以及花园短石沿、树行。两侧短翼共同锁定凹面，而不是把整条森园北侧的旧教1或教3南门复制过去。
- 证据图可辨：深灰分块勒脚、暖红首层、上三排深框玻璃与浅米灰成对格、间隔的红竖肋、上下层之间浅色削角窗裙、通长腰线、挑檐及暗落水管。把这些重复构造布置在已有约 68.73 m 的北凹线（西端 367.338/207.088 至东端 436.032/209.303）；18个窗轴是从两机位可见节奏拟合的建模数，树后遮挡窗不能逐个确认。使用四排窗，不做南主门式的门廊、不猜北门牌及室内；足迹、屋顶和其他侧、朝北的短翼均未变。尺寸和材料色来自视觉估设，不是测绘或实测。
- 图像光影、树木和人物没做贴图，也不随源码发布。窗洞止口为独立薄构件接在原墙，未在主体打孔，无外部纹理依赖。

构建方法为 `apply_teach2_north(scene,parent,layers)`；重开运行 `check_teach2_north(scene,layers)`。新增对象以 `B009北凹面全景实证` 标记，不计作东折角补件。

以 v37 delivery-ready 为基底，Blender 4.3.2 重开：459 个可编辑网格；144 次玻璃、72 次竖框、36 次窗裙、18 次凹面旧墙贴合、7 次短翼/屋顶范围外检查全部通过。所有旧对象的顶点数和位置相同。未随此组件实渲全场。

## 西短翼朝北侧的下部

北面西短翼的低窗口不是已做的 i10 外西墙，也不是凹入的 i1 长墙。[068 / 6664850 / 63820787 b](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820787/imgs/mobile_b.jpg)右部与校建处[淼园揭牌实景 212400](https://xyjs.cugb.edu.cn/upload/resources/image/2022/11/03/212400.jpg)对照，见同一侧短翼的偏西红色端墩、浅腰线、暖红首层和深灰石勒脚。靠西端的三组深框低窗可从两视角交叉定位；[066 / 6664852 / 63820785 l](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820785/imgs/mobile_l.jpg)只复核这一侧拐角与车道关系，不补被挡的细部。沿 i11 建可编辑的石基、腰带和这三组低窗，尺寸按照片比例估设；不猜东半遮挡处门窗、上部轴数，保留足迹、屋顶和两相邻实证面。树木、车辆、人物和照片均不入模型。

校方导览 HTML 中，067 对应材质 63820786，068 对应 63820787；本页原链接曾误指主路机位，现按场景编号校正。

## 东短翼朝北侧的下部

沿 B009 原轮廓第 3 边（435.837/215.309 至 451.994/215.835，16.17 m）补足东短翼朝淼园一面，不是东侧窄巷的第 4 边。[067 / 6664851 / 63820786 b](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820786/imgs/mobile_b.jpg) 左侧凸墙有三组低窗，靠外一组被景观灯挡住大半；[065 / 6664853 / 63820784 r](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820784/imgs/mobile_r.jpg) 中“淼园”石之后、教13停车带对面的红砖墙可复核三组低窗以及端墩、深灰石勒脚和浅灰腰线。官网没有对全景标明拍摄日期，未假定为 2026 实拍。窗尺寸与落位为按照片比例建模；两端留实墙，不把三个窗平均铺满。暖红饰面在三处低窗真正分段，玻璃面较红饰面外侧后退约 36 mm（模型值），原楼体未开通室内。树后上部及凹面内返墙不补，不改变建筑轮廓、地面、邻栋或西短翼。原始影像不入场景。 两原生 2500 px 核验 SHA-256（067/b、065/r）：`6564edc12a1bb34c7a5ca204cd2ae8dc91d2d7ca63458ddd73624bbeec641f1d`、`f7b7d8c8fc9736dd590e61d87dc84ce4f041ea3f637fb92ad732a20be4cc4cf6`。

以下命令使用 release `cugb-campus-95a0e69a74d3` 对应 Blender 文件，修改另存，再独立重开确认：

```sh
p=lod/campus-finish/refine_teach2_ne_wing.py
layers=lod/conference-east/scope-layers.json.gz
blender -b BASE.blend --python-exit-code 7 -P "$p" -- --layers "$layers" --out "$PWD/AFTER.blend"
blender -b AFTER.blend --python-exit-code 7 -P "$p" -- --layers "$layers"
```

复核几何：15 个 B009 所属网格，3 处模型受体、6 次玻璃及窗框、8 次勒脚与腰线、3 处端区实墙、3 处凹入玻璃深度、4 处边界外无改动探针。

隔离预览用于检查下部，不是整栋完成图（未核上层不计为本次成果）：

```sh
blender -b AFTER.blend -t 6 --python-exit-code 7 \
  -P lod/campus-finish/render_teach2_ne_wing_preview.py -- "$PWD/b009-ne-wing.png"
```
