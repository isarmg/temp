## B010 科研楼（校方平面图：综合科研楼）

[南立面](research-front.jpg) · [主门与步道](research-entry.jpg) · [东南角](research-corner.jpg)

### 定位依据

- [校方校园图](https://www.cugb.edu.cn/pano/qjxy/b/assets/60ajkOumea7/image/38117b200893ff3db6966390bc5f11cav5.jpg)把“综合科研楼”标在探工楼、综合教学楼北侧的长方形楼体内。按已有[地标拟合](verified-building-names.json)，原图层 `w244249220` 的质心投到 1250 像素宽示意图约 (931,284)，落在该楼内。保留 B010 档案，不新计建筑。
- [学院路校区全景](https://www.cugb.edu.cn/pano/qjxy/b/) 073 / 6664845 的“综合科研楼”热点约 357.5°，相邻 072 / 6664846 的“综合教学楼（教13楼）”热点约 189.8°，与道路两侧的相对方位一致。角度按 `(ath − north) mod 360°` 估计。073 的 f、l、u 面用于判断南面，074 / 6664844 的 r 面和 072 的 r、b 面复核端部与前庭，071 / 6664847 的 l 面辅助辨认东侧。
- [校方建筑介绍](https://www.cugb.edu.cn/xyfg2/39108.jhtml)及[南面斜拍照片](https://www.cugb.edu.cn/u/cms/www/202008/18092041bqqs.png)与全景中的双竖带、成组窗洞、檐线、门前玻璃围护一致。原版只写可交叉印证的“综合科研楼”五字；东侧蓝牌后按全景独立精修，并补同版反白盾徽，详见 [科研楼东侧牌](RESEARCH-EAST-SIGN.md)。无法读清的小字和海报不复刻。

### 观察和估设的界限

南面基座可见三排开口，上部八排，每排中段十轴、两端各两小窗，另有两条折面蓝绿玻璃带。还原了内退窗洞、部分开启扇、窗帽、三段夹玻挑篷、浅石柱、双扶手和踏步。两侧分段玻璃围护只表现可见部分，不推断地下动线。前庭按道路 `w437731462` 北侧实际折线接坡；路缘、植被、灯、公告设施、台阶和铺装细部为视觉拟合，不是无障碍或施工设计。

**窗排不等于总层数。** [校方单位地址](https://www.cugb.edu.cn/fzdw.jhtml)另有科研楼 12 层的记录。底图 14 层换算的 51.75 m 是旧估值，原网格与属性以可逆遮罩留存。把 6664845 校平后，南面可见墙高约为正面宽度的 0.60，以底图南边约 67.8 m 推得约 40.7 m，仅作本版视觉高度。未见的背面、两侧仍用低精度体量表达。屋面另有[两期航影支持的三段近似退台](refine_research_roof.py)，不据此判定实际建筑总高度、精确屋面高程或楼层用途。[新视角审计](RESEARCH-UPPER-VIEW-AUDIT.md)没有得到足以校准北墙、东侧上部的新影像。未引入外部贴图、字体或动画。

### 复现

在 `lod/campus-finish` 主装配中对原 B010 调用一次 `refine_research.apply_research(scene, data)`；静态视角参数见该模块 `RESEARCH_VIEWS`。示图为实际 Blender Cycles 静帧，960 × 640，16 采样，使用既有 `refine_zhongbei_walk.preview_filter` 对静帧作边缘保留降噪。工程内不保存此预览处理。

从 `cugb-campus-3d` 运行以下命令验收已装配的成果：

```sh
blender -b lod/campus-finish/cugb-campus-integrated.blend --python-exit-code 41 \
  --python lod/campus-finish/check_research.py
```

检查唯一根对象、旧件隐藏、位置及网格、实际窗轴；沿五条横向分布的取样线，从道路到门前检查降坡、路缘断口与三道台阶，避免中线已通而两侧仍被路缘截断。场景中可在 B010 的下级集合独立编辑各部件。
