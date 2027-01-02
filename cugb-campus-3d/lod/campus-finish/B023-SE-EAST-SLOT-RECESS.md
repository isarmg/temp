# B023 东南角石材塔柱东立面局部真凹窄窗

## 证据与边界
校方校园全景107站后向，近景同时见东南角塔柱东面两根窄窗列，中高部为深色光影与石材侧口；106站左向远景确认两竖列与塔柱屋顶相对位置，107站仰向补充中高窗列及同一角柱连续性。原图不用于材质贴图。该处与既有西南角的西、南两列真凹窗不同，东南角南立面保留旧态。原建模轴线 x=26.75、y=5.93/7.12 沿用；深度0.40m为局部比例化假设，非现场量测。仅转换已有13排之中上10排，各列最低3排由于遮挡保留原状。无新增楼层、门洞或实测宣称。

- [107/b](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820826/imgs/mobile_b.jpg), SHA256 ec5bf29ed10f64ab6cb927d390750222be64638174bbac4eb5a1b7ce928fdca7
- [107/u](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820826/imgs/mobile_u.jpg), SHA256 941fb453b4f36d5e11d6f3012c9690666dabe32b5c47665e9f507c1fb5ca9415
- [106/l](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820825/imgs/mobile_l.jpg), SHA256 f36d46490e172bae6133788591199c2627bf59c3cf555f731519347d09cddb16

## 实体实现与回归
五个实体网格（20箱可逆切型、石材内缘、深色背衬、内退玻璃、压条）。切型只在东南角塔柱与东面石缝两个原对象上进行EXACT布尔差，原墙体实际体积减少12.9991m³，既有表面高窗480顶点通过精确顶点组可逆隐藏，低窗仍可见。原南窗13个控制、46个原墙/低窗控制、新玻璃及框200射线、251个旧网格原数据签名在实物验证时保持。既有西南角窗、主楼北立面、天井、屋面、南屋面及西牌原检查完整执行。

本地以官方15真实对象fixture加已通过的西南角窗候选 b023slots-candidate.blend 为基准，独立Blender进程打开新候选再运行检查，不以脚本生成但未打开替代。原数据签名不包括仅精确指定的两个新Boolean和三组新Mask/VertexGroup；新检查分别认证其实际状态及真实射线。
