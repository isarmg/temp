# B011 综合教学楼（教13）｜西南转角双圆口

在同一座楼的西南角，西向和南向各有一道圆口，分别落在两面正交外墙上，不是同一照片跨面重叠，也不是校徽。本批补两道浅石圆框、可独立编辑的内栏和暗部，以及西面三排可辨双格小窗。西面补四道短浅蓝灰分缝；南面已有三道不重做，只接最上一道。

## 识别与来源

- [校方全景 002/b（6664916）](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820721/imgs/mobile_b.jpg)：从西边看，连续西廊在画面左，南端墙在右。圆口中心在原 2500×2500 单面约 (415,529)；其右下沿边可区分 3 排双格，下段树冠遮挡。用 002 的 r / b / u 重投影（yaw 144.2°、pitch 23.3°、水平视角 22°）时，左近另一栋楼不会与这一塔端连成同一栋。
- [校方全景 012/u（6664906）](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820731/imgs/mobile_u.jpg)与[同站 012/b](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820731/imgs/mobile_b.jpg)：将 u/b 投影至 yaw 140.8°、pitch 37.7°、水平视角 21°，能同时看到左侧挑廊的板端、朝南的圆框内栏及右侧已有南墙窗。南向圈在 u 面原像约 (2195,68)，不是西面的另一裁切。两圆在模型中分别以原西、南墙的法向定位。
- [学校账号 2017《以小见大》](https://www.sohu.com/a/209496128_407323)的[综合楼近照](https://5b0988e595225.cdn.sohucs.com/images/20171209/3de9226af23b40498b142f3de0a1ebfa.jpeg)确认西端圆框是内嵌细横栏的开口；右下角小窗是两格，不是圆形校徽。校方[建筑介绍](https://www.cugb.edu.cn/xyfg2/39114.jhtml)的主入口照片是北面，仅复验建筑身份，不为本批的南窗定位。
- 引用的实景只作依据；全景及近照未打包或贴进模型。不同机位不可由无标定相机获得施工尺寸。两圆框统一按外径约 2.084 m、中心高约 31.55 m 视觉配准；高度与旧楼网格相配，不代表实测几何。只表现可见开口深浅，未打穿原墙，也不重构影像之外的屋顶、室内或背墙。真实上沿局部有阶梯状轮廓，目前不改原屋面。

## 编辑、复现和检查

- Blender 组件组 `B011 · 综合教学楼 | 西南角圆口与小窗`：共 17 个原生网格，均归于原 B011。不修改原楼的材质、面或屋顶；不重复南墙既有三道层带，不改西、东挑廊与三处门阶。关闭这一组可恢复原外观。生成及核对分别为 `apply_teach13_sw_openings(scene,parent,layers)` 和 `check_teach13_sw_openings(scene,layers)`。
- 项目根目录下可从含旧南窗和六处已核入口/立面组件的 v45 输入复现。已有本组则只跑检查和预览。

```sh
F=lod/campus-finish
L=lod/conference-east/scope-layers.json.gz
blender -b previous.blend --python-exit-code 3 -P "$F/refine_teach13_sw_openings.py" -- "$L" teach13-sw.blend
blender -b teach13-sw.blend --python-exit-code 3 -P "$F/check_teach13_sw_openings.py" -- "$L"
blender -b teach13-sw.blend -t 2 --python-exit-code 3 -P "$F/render_teach13_sw_openings.py" -- "$L" preview 26 820
```

v45 原楼体裁出 246 原件，经上述入口生成后重新打开验证：两墙法向正交，37 个贴合点、24 个圆边、10 个暗部、24 个栏杆正视点、16 个栏端接触位、6 个小窗暗格、15 个小窗框窗沿及 10 个新分缝点通过；另保留 6 个既有南带点和 6 个邻墙点。v45 整景原有 B011 模型部件的顶点、面索引、变换、材质指派不变。西三低廊、上五廊、东八廊、既有南窗、北牌和三处门阶回归保持。北面两端原有简化圆饰保留，未改成带栏圆口；未补不可见的西墙窗，此批不以补局部代作整楼完工。
