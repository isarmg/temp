# 中国地质大学（北京）学院路主校区 · 可编辑 3D 模型

范围为北京市海淀区学院路 29 号主校区及近邻背景，不含雄安、海南校区。下方底模只含室外；后续精修版另含已建的体育馆室内场景。[校方校园资料](https://www.cugb.edu.cn/xyfg2/)用于核对地址、校门朝向和主要楼名；平面几何来自公开地图。[校园边界](https://www.openstreetmap.org/way/245164271)用于划分主校区。不是工程测绘，也不是按照片重建的实景扫描。

## 下载最新精修版（推荐）

在 [仓库 Releases](https://github.com/isarmg/temp/releases) 中选择最新正式发布、名称以 `cugb-campus-` 开头的版本（不是仓库通用 Latest）。下载其中 `cugb-campus-integrated.blend` 与 `SHA256SUMS`。该可编辑文件整合校园外观细化及体育馆室内场景，每期更新通过实际 Blender 重开验证。另见 [实景精修阶段记录](lod/campus-finish/CAMPUS-COVERAGE-REVIEW-50.md)。最新更新见[2026-12-30第一批](lod/campus-finish/CAMPUS-REFINEMENT-2026-12-30.md)、[第二批](lod/campus-finish/CAMPUS-REFINEMENT-2026-12-30-B.md)、[第三批](lod/campus-finish/CAMPUS-REFINEMENT-2026-12-30-C.md)、[第四批](lod/campus-finish/CAMPUS-REFINEMENT-2026-12-30-D.md)、[第五批](lod/campus-finish/CAMPUS-REFINEMENT-2026-12-30-E.md)和[第六批](lod/campus-finish/CAMPUS-REFINEMENT-2026-12-30-F.md)。另见[2026-12-31新一轮精修](lod/campus-finish/CAMPUS-REFINEMENT-2026-12-31.md)。另见[2027-01-01凌晨精修](lod/campus-finish/CAMPUS-REFINEMENT-2027-01-01.md)、[上午精修](lod/campus-finish/CAMPUS-REFINEMENT-2027-01-01-AM.md)、[下午首批](lod/campus-finish/CAMPUS-REFINEMENT-2027-01-01-PM.md)、[下午第二批](lod/campus-finish/CAMPUS-REFINEMENT-2027-01-01-PM-B.md)、[下午第三批](lod/campus-finish/CAMPUS-REFINEMENT-2027-01-01-PM-C.md)、[下午第四批](lod/campus-finish/CAMPUS-REFINEMENT-2027-01-01-PM-D.md)、[下午第五批](lod/campus-finish/CAMPUS-REFINEMENT-2027-01-01-PM-E.md)、[下午第六批](lod/campus-finish/CAMPUS-REFINEMENT-2027-01-01-PM-F.md)、[下午第七批](lod/campus-finish/CAMPUS-REFINEMENT-2027-01-01-PM-G.md)、[下午第八批](lod/campus-finish/CAMPUS-REFINEMENT-2027-01-01-PM-H.md)、[下午第九批](lod/campus-finish/CAMPUS-REFINEMENT-2027-01-01-PM-I.md)、[下午第十批](lod/campus-finish/CAMPUS-REFINEMENT-2027-01-01-PM-J.md)、[下午第十一批](lod/campus-finish/CAMPUS-REFINEMENT-2027-01-01-PM-K.md)、[下午第十二批](lod/campus-finish/CAMPUS-REFINEMENT-2027-01-01-PM-L.md)和[最新覆盖与缺项](lod/campus-finish/CAMPUS-COVERAGE-CURRENT.md)。精修是依据公开照片、全景、地图和用户纠正完成的模型，不是工程测绘。

## 原始底模：打开与重建

- **[原始室外底模 Blender 文件](model/cugb-xueyuan.blend)**：用 Blender 4.3 或更新版本打开。校区 114 个建筑、街区 10 个建筑分别保留单体网格，已实测读取和导出。选择建筑，在“对象属性 → 自定义属性”查看地图 ID、轮廓来源及高度来源；Outliner 可独立隐藏示意门窗、绿化、道路与近邻背景。
- 场景单位为米，Blender 中 X 东、Y 北、Z 向上。地面是平面示意，不含地形实测高程；楼内、窗型、树位和施工方案未测绘。
- **[GLB 交换格式（ZIP）](model/cugb-xueyuan-glb.zip)**：解包后可在 Blender 或支持 glTF 2.0 的查看器中打开；已实际回导 Blender。
- [构建摘要](model/build-summary.json)记录对象及版本。模型不引用外置贴图、第三方 Blender 插件或云端脚本。

对已附的固定底图重新建模，无需重新联网下载数据：

```bash
sh rebuild.sh
# 如需同时渲染原始斜俯视图：
sh rebuild.sh --preview --samples 48
```

Windows 在项目目录运行：`.\rebuild.ps1 -Blender "C:\Program Files\Blender Foundation\Blender 4.3\blender.exe"`；如果 Blender 已在 PATH 可省略 `-Blender`。也可直接运行 `blender -b --python build_blender.py`。脚本复现建筑几何和来源字段，不承诺跨 Blender/操作系统二进制完全相同。

## 数据底图

- 北京时间 2026-12-14 提取校园建筑轮廓、道路、场地与部分校门点。项目按 WGS84 / UTM 50N 投影，以 116.3406423°E、39.9886573°N 的投影位置为局部零点，X 东、Y 北，单位米。
- 首轮识别校内建筑对象 114 个，其中 43 个有名字。114 个建筑对象中，4 个有公开高度值（其中学17楼 49.95 m 来自校方），21 个由资料层数换算，89 个仍为估算。地图标注值未经实地复测，层数换算值也不是测量值。
- 建筑以可读的体量表示；不能用来做施工、室内导航、消防、实测高度或最新改造方案判断。对边界附近存在重叠的开源数据、未入图的附属小建筑、园林树木和立面细节保留不确定性。

复算底图（Python 3.10+、Shapely、pyproj）：

```bash
python -m pip install -r requirements.txt
mkdir -p sources
gzip -dc sources/cugb.osm.gz > sources/cugb.osm
python prepare.py
```

地图数据 © [OpenStreetMap 贡献者](https://www.openstreetmap.org/copyright)，下载数据与派生底图依 [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) 使用。原始出版链接见 `SOURCES.md`。

## 预览

![主校区斜俯视效果](preview/cugb-campus-overview.jpg)

[查看有建筑标注及高度来源图例的总平面](preview/cugb-campus-plan.png)。

预览由同一模型渲染与同一底图排版生成。用 `sh rebuild.sh --preview --samples 48` 渲染，再运行 `python make_preview.py`。生成中文排版需要 Noto Sans CJK 或通过 `CUGB_CJK_FONT` 指定自己的中文字体；如有需要可用 `CUGB_LATIN_FONT` 指定拉丁字体。

## 逐栋建筑图册

[下载离线图册 ZIP](atlas/cugb-building-atlas.zip)，解压后双击 HTML。图册覆盖 114 个校区建筑对象，另有 10 个近邻对象可切换；每个单体有两侧轴测、平面图、轮廓口径、地图名称（若有）、高度来源和唯一编号。可按编号或名字搜索，也可在校区缩略图点选建筑。[建筑 CSV 索引](atlas/building-index.csv)便于核对和补录。图册不加载在线地图、第三方脚本或图片；轴测图是几何示意，不是照片。

运行 `python build_atlas.py` 可从同一份数据重建 HTML 和 CSV。验证选择与搜索：`npm install --prefix test-browser linkedom`，再运行 `node test_atlas.cjs`。Node 运行环境只用于验收，不是浏览图册的要求。

## 逐栋编辑与细化版本

- 在 Blender 的 Outliner 搜索 `B021` 可定位学17楼。校区编号 `B001–B114` 均为独立对象，近邻用 X 编号。俯视时可以打开「08 · 逐栋编号」集合；启动重建时加 `--show-ids` 可默认显示。
- [重点建筑细化与资料说明](LANDMARKS.md)。官方资料未覆盖的楼宇仍标记估算高度或示意立面。
- 按编号导出：`blender -b model/cugb-xueyuan.blend --python export_building.py -- B021`。使用 `--all` 导出校内 114 个独立 GLB，默认每栋归零放置；用 `--keep-position` 保持校园坐标。

[下载 114 个独立 GLB 的 ZIP](atlas/cugb-individual-buildings.zip)：每栋各一个文件，已校验建筑编号、地图对象号和模型高度。按需导入 Blender，不必加载整个校园。[地标近景](preview/cugb-landmarks.jpg)是从同一 Blender 场景逐栋渲染，不是实景照片。

复现近景：`blender -b model/cugb-xueyuan.blend --python render_buildings.py`，再运行 `python make_building_sheet.py`。导出独立模型后，可用 `python verify_individual_pack.py` 验证公开 ZIP 与建筑索引一致。

### 114 栋逐栋渲染

[查看全部六页逐栋渲染图](preview/sheets)：[B001–B020](preview/sheets/cugb-buildings-01.jpg) · [B021–B040](preview/sheets/cugb-buildings-02.jpg) · [B041–B060](preview/sheets/cugb-buildings-03.jpg) · [B061–B080](preview/sheets/cugb-buildings-04.jpg) · [B081–B100](preview/sheets/cugb-buildings-05.jpg) · [B101–B114](preview/sheets/cugb-buildings-06.jpg)。每张小图均单独布置正交相机，用当前可编辑 Blender 模型逐栋渲染，不是从校园全景裁切。

```bash
blender -b model/cugb-xueyuan.blend --python render_buildings.py -- \
  --all --samples 13 --out preview/all-buildings
python make_all_building_sheets.py
```

- 2027-01-01 下午第十三批：[实景校正记录](lod/campus-finish/CAMPUS-REFINEMENT-2027-01-01-PM-M.md)（科研楼东返、东小场、学10北墙、图书馆及西看台）。

- 2027-01-01 下午第十四批：[实景校正记录](lod/campus-finish/CAMPUS-REFINEMENT-2027-01-01-PM-N.md)（海业楼两层体量、逸夫楼西端、学15入户铺装、阶梯教室和西看台）。

- 2027-01-01 下午第十五批：[实景校正记录](lod/campus-finish/CAMPUS-REFINEMENT-2027-01-01-PM-O.md)（新增地质工作者石像、学10前坪、教1东凸翼、南翼楼及会议中心屋面）。

- 2027-01-01 下午第十六批：[实景校正记录](lod/campus-finish/CAMPUS-REFINEMENT-2027-01-01-PM-P.md)（学17屋面、保留B100长屋、学16绿篱、图书馆西北铺地、会议中心南厅屋面）。

- 2027-01-01 下午第十七批：[实景校正记录](lod/campus-finish/CAMPUS-REFINEMENT-2027-01-01-PM-Q.md)（东1/东2 L形坡屋顶、学14转角、新生代支径、会议中心采光格架及B099屋面色）。

- 2027-01-01 下午第十八批：[实景校正记录](lod/campus-finish/CAMPUS-REFINEMENT-2027-01-01-PM-R.md)（西场北三蓝篮球场、学10东北暖砖前坪、北区低屋、东1楼南墙及CI兼容性）。
