# B013 学18楼：2023双站证实北退院中高玻璃及两翼端红砖层带

## 证据与边界

- 学校官方 [学18楼](https://www.cugb.edu.cn/xyfg2/39117.jhtml) 与[2020网站原图](https://www.cugb.edu.cn/u/cms/www/202008/18092548r7gk.png) 实际显示同一U形双红砖翼、中央蓝色竖向玻璃幕墙、两翼外端浅色横层线与单窄窗轴、侧面阳台。官方图片的实际拍摄日期未独立核实；不按旧照片复制底层门、内构或西侧墙。
- **新独立实景**：百度成府路[2023-01-03东机位](https://map.baidu.com/#panoid=0900220012230103103749923AP&panotype=street&heading=157&pitch=18&l=18&tn=B_NORMAL_MAP)及[中间机位](https://map.baidu.com/#panoid=0900220012230103103748501AP&panotype=street&heading=145&pitch=18&l=18&tn=B_NORMAL_MAP)。日期取全景ID中年月日；两站各自独立。东站清楚显示退墙中轴高蓝玻璃、六樘竖分格（边樘较窄）、两北端砖墙上白层带和单窄窗轴；中间站角度和树遮不同但同一完整玻璃主竖带与两端重复层线可辨。靠地段和中间站右缘局部树遮，绝不补底层或西侧；校方旧照支持相同拓扑和分格，非另一测绘点。照片SHA及原网址见证据TSV git blob b6e8e5a25352151dec34d5be2881bb837a8f23dc；旧西面检索阴性，没有建西外墙。原照片不入仓。
- official15真实原模读点：北东端原段 3→4，长7.7543247m；北凹庭底墙 5→6，长25.2795482m；北西端7→0，长10.9239778m。南北原U形、档案55.70m相对当地Z=-.020、世界檐口55.680m，真实原始44.79m壳与形态开关均保留。两站和官网图北端转角与凹庭拓扑一致。实际探查63条正面0.42m近射线（每面3横位置×7高度）全部只命中B013原无饰面根壳；实证缺项。原探查CI 53274370798/job164982231808，完整原日志 git blob b36c95333efc60e2a3a5339e67170e3f392ddb84。
- 从公开站位BDMC近似反算至原UTM本地坐标东站(-167.08,341.92)，中间站(-186.17,343.24)。使用四个可辨北翼竖边的近似视线作保守透视配准，东站明显玻璃可见轮廓投至北凹墙局部u约5.8–6.4和17.9–18.4m；中间站树遮右缘/斜视致偏差大，不用其被遮轮廓拟合绝对宽度，作为同一位置、纵向连续性和两端构造类型复核。相机姿态拟合有边界限制，非精密标定，探索性脚本 git blob 931958770f5ec8f8fba717decd3f2a955251c59e。最终仅取已可辨玻璃主体核心名义u6.60–17.80，宽11.20m；高段使用原16层名义层位4–14（13.706–52.182m），不外推树遮下端及顶部结构。北端窄窗列分别约为东翼宽的.745和西翼宽的.18（从相应局部边起）且只取同一上述中高段。北回折侧墙、未辨具体窗、底门、整个外西侧与地面不补，不把局部估配当完整立面测绘。

## 模型与集成

`refine_b013_north_facade2027.apply(scene)` 在旧学18西屋面8件后调用。`check(scene)` 加入统一保存重开。10个闭合正体积可编辑网格，66块核心中高蓝玻璃、22独立分格窄窗及暖红墙/浅色层线；六樘11层实际可辨核心近似建模，不造室内，原墙壳仍作实际承托。新增实物仅微嵌旧面避免缝，未覆盖原南/东窗、屋顶、低位、踏步、地面或外西区。新对象沿原B013的档案高度开关，关闭旧檐高时新10网格全部通过相同MASK驱动隐去；重新启用真实面恢复，无浮物。

最终校验 `verify_integrated.py` 精确 allowlist 仅增加：
```python
from refine_b013_north_facade2027 import check as check_b013_north_facade, COL as B013_NORTH_FACADE_SCOPE
north_names = {"B013北立面 · 中庭蓝玻璃面板","B013北立面 · 中庭浅色幕墙梃"} | {
    "B013北立面 · " + wing + part
    for wing in ("北东翼端","北西翼端")
    for part in ("红砖墙带","窄窗玻璃","窄窗浅框","白水平层带")}
north_meshes = set(bpy.data.collections[B013_NORTH_FACADE_SCOPE].all_objects)
assert {o.name for o in north_meshes} == north_names and len(north_meshes) == 10
assert all(o.type == "MESH" and o.parent == root for o in north_meshes)
enabled_meshes.update(north_meshes)
# Original allowlist and expected(driver, "1-enabled") unchanged.
# In readback:
readback["B013_north_facade"] = check_b013_north_facade(exterior)
```
保持原 `check_static_eave_controls` 驱动表达式、单一属性目标、原shape key和原全部既有集合；新增集合的双态真正检查在模块check中执行，保存后独立冷开同样逐件测试。

## 真实局部验收和历史记录

基线 GitHub 官方release cugb-campus-5403110f65ac/cugb-campus-integrated.blend，SHA256 5b4c9e581eef955a3cc7a785e6095d2de062c0085105476564049c3a55d8f5d4。Blender 4.3.2 原版32f5fdce0a0a、tar SHA256 4da1c956673c0485e63054e563ee69198cc8f80d8157dd7592dffc8a6a5592e6。脚本为队列125 ab3d3200eca4ff8dc22ae3a78bd3fe92b438fd81；官方15并不含队列后置旧西屋面8件。首轮独立run53274996105/job164984255505 **仅原检查阶段失败**，原roof集合缺失并被旧check按设计拒绝（未执行新apply、无候选），完整原日志blob500bc2947de9eb51055ecb5e2707b48a641f7456。修正仅测试先实际应用既有q125原西屋面8件并做原验收+签名，不改动旧检查或新方案。官方15的11385真实对象裁出175对象局部夹具，再实际重放8件；全部183旧mesh的顶点、面、父/矩阵、集合、材料、可见性、modifier及shape key原始数据签名一致。

第二轮实际隔离完整apply保存、独立冷开均成功：[GitHub Actions run53275308539/job164985276113](https://github.com/isarmg/temp/actions/runs/53275308539/job/164985276113)、[实际候选与原三日志artifact18456298825](https://github.com/isarmg/temp/actions/runs/53275308539/artifacts/18456298825)。新10闭合mesh、367实际新表面场景射线、734实际新体/原壳BVH、32留白原壳负例、12旧实体BVH候选对无交；新10件旧档案开关双态独立冷开再次实测。旧档案檐口55.68、672闭合上墙、209屋顶+139排除凹庭/外部、1170低段；旧6180迁移构件、4428支撑栏、96层板接点、旧东10阳台和南18阳台、16开框+16接点、90侧栏净空、旧南檐3格，以及西屋面三实体259+20射线全部按原检查执行且结果相同。此是实际局部QA，不是整校正式发布。

- 最终源码 `refine_b013_north_facade2027.py` blob b2cd8fd07222910723bc3afa13e98dcf1c4a1d2f
- 夹具 `fixture_b013_north_qa.py` blob 24f4177cc0979bc75a0d67a839fa595563083502；最终测试 `test_b013_north_qa.py` blob 604edd32981a90c1f71e0b0b8bcb7ba0687f5e8c
- 完整原成功GitHub job日志（并非重新整理日志）blob 8965e33415f14a806af8dda8b1bc068c043acc74；实际冷开candidate SHA256 4ea569620716e64fc59f30f687867538258a457ce0e84ba8901b35ea8235e3d1；fixture SHA256 b37df6a1642028fd0233e59ed1df9d0d0db2220deedf631dca3b6be6c27de096
- artifact zip SHA256 f83e5115bd83d5ed01c990a0f16568c27de3084a6eecac074e7c0da9d9be770e，原独立文件日志 SHA256：apply c2d29f2874db0e2286d3c5b0d1e7c8bfeaccd87ce4232638fa55d49af4b28d0d；cold 1b8b3fc4bd392ed64e89fb252e2d7d703f575a9d99553fc4e4c1d52ced2e9749；fixture b461a5eb29bad2f9ace9711029b29b5694f1f0fa29daf6028efcf90362ddae4f。三个日志文件保存在artifact；另已持久保存完整job文本blob，不声称单个文件分别已git blob备份。
