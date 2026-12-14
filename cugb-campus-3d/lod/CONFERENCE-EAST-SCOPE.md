# 国际会议中心及以东 · 重点实景风格区

以北地国际会议中心 **B023 / OSM w299166909** 的东侧外墙延长线为西界，保留会议中心整栋；其他建筑、道路和广场只保留界线东侧，越界建筑仅保留东侧那一部分。新版没有春晖广场或其他西侧景物。范围向东至学院路东门，南、北沿原校区及已建底图近邻。有 55 个校区建筑对象、6 个近邻参考对象，其中 4 个建筑在西界处作裁切，旧楼号不变。

```sh
python lod/prepare_conference_east.py
```

## 照片和格局依据

- [国际会议中心校方介绍与照片](https://www.cugb.edu.cn/xyfg2/39107.jhtml)：浅米色石材、深色的通高玻璃、顶部透空门框、一侧规则窗格、低层入口雨棚。官方只明确总建筑面积约 2.7 万平方米、369 间客房，**未查到实测高度**。照片用于辨识构造，不把地图中统一 25 层的标签当成整个复合体的高程。
- [校方广场介绍](https://bm.cugb.edu.cn/70xq/c/2022-10-31/765528.shtml)明确春晖广场紧邻西门；新版只保留会议中心本身的西立面，不建广场。[运营方公告](https://bm.cugb.edu.cn/ddgjhyzx/c/2026-09-20/857707.shtml)另确认北侧餐厅入口。南、北楼存在，南楼二层报告厅有公开资料；不根据外景臆造室内。
- [夏日广场与校内道路](https://www.cugb.edu.cn/xynews/43236.jhtml)：夏日广场采用花岗岩地面，南侧紫藤廊架，摇篮路两侧的高杨是外观线索。冬旭广场在东门内，雕像位于广场西侧面向东。与地图中另一个“冬日广场”不强行合并。
- [四层餐饮中心](https://www.cugb.edu.cn/xyfg2/39115.jhtml)位于夏日广场西侧；校方照片显示面向广场的低层带弯折玻璃面和砖石交替饰面。其实际尺寸、窗格数与紫藤廊架布置按概念重建处理。
- 东门校准见 [实拍参照](EAST-GATE-REFERENCES.md)。没有校方航测网格，照片只作为构造、色调和常见细节的参考，不作为发布模型的贴图。

继续以米制、独立可编辑几何生成。对校方未公布的尺寸、材质光泽、树位和季节状态保留“估算/示意”说明。

## 用 Blender 重建

```sh
python lod/prepare_conference_east.py
blender -b --factory-startup --python-exit-code 7 --python build_blender.py -- --layers lod/conference-east/scope-layers.json.gz --out lod/conference-east/base
blender -b --factory-startup --python-exit-code 7 --python lod/build_conference_east.py -- --width 1284 --samples 48 --views conference plaza east-gate
```

需要 Blender 4.3 或更新版本，以及 Shapely、pyproj。输出 `lod/conference-east/cugb-conference-east.blend`，可分别编辑建筑、材质、道路和植被。顶视核对时在 Outliner 开启「05 · Sentinel-2 对位底图（默认关闭）」的视图可见性，再切换到顶视（小键盘 7）。若要渲染底图，同时开启集合的渲染可见性。原生 10 米像元不用作立面纹理，日期与坐标见 [卫星底图说明](satellite/README.md)。

## 地面视频与全景补充

- [海淀融媒《学院路里看学院》第五集](https://peking.bjd.com.cn/content/s6ab9c75ee4b0e42f8f00ea44.html) 是学院路校区的官方报道，可作为核对校园环境与博物馆的补充来源，不作建筑尺寸测量。
- [学校全景入口](https://www.cugb.edu.cn/qjxy.jhtml) 与 [校园风光目录](https://www.cugb.edu.cn/xyfg2.jhtml) 用于整理有明确楼名与方位的视角；不混用武汉或雄安校区的照片。视频与原照不随工程发布。


### 参照的采用状态

| 区域 | 可用于重建 | 仍属估设 |
| --- | --- | --- |
| B023 国际会议中心 | 校方外景：通高石门框、后退的深色玻璃、侧向成列窗、低层入口 | 门框精确宽高、幕墙构造、完整背立面 |
| B036 餐饮中心 / 夏日广场 | 校方餐饮中心外景和校园景观说明：弧形玻璃、浅色分层和红砖两翼；花岗岩及南侧紫藤廊 | 门窗节距、铺装排版、植被位置和季节色 |
| 摇篮路 / 东门 | 地图路位、校方杨树林荫说明、维基共享资源有相机位置的东门照片 | 树冠的逐棵尺寸、栏杆精确配件、部分道路边界细节 |
| 其他东段建筑 | 原地图轮廓、可确认的楼名及楼层资料 | 未取得所有朝向的清楚照片，不按实景精度验收 |

海淀融媒视频对照抽帧涵盖约 5 秒至 5 分 20 秒，主要为馆内采访和展品，未作为前三项的外立面测量证据。[CUGB 春日校园 Vlog](https://www.bilibili.com/video/BV1Ub41157eb/) 可作为候选资料，未核对的镜头不用于修改几何。

待核对：官方把[地调楼与教14楼](https://www.cugb.edu.cn/xyfg2/39113.jhtml)记为同一栋，而当前地图底图分别标注 B019 和 B105，且是不同位置的轮廓。未凭名称合并几何，也不会把同一张照片套到两栋楼上。
