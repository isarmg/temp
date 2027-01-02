# B021 学17楼北长墙六轴实景校正（候选，不是实测楼层）
本任务此前独立街景、历年校方原图核验报告 blob 354b70521ae897bfd60342ccada4b68fd842c530；逐原图 URL/SHA TSV c126d51ad329da559cec5beb960e1a4d3ad883f7。2023 冬季站0/1同向及5反向，2021站2春季图，与校方091/f/l/u相互印证六宽封阳台窗轴、五凹设备栏道、12完整可辨水平阳台带。外墙下部遮挡，不能推断完整楼层数。高度独立估算约39–44m，北翼独立屋面退阶及接合边界仍未知，故不改整楼官方49.95m名义高度、原根最高49.99m、既有14名义z带、东/西端、门厅、基座、南北两屋面和中庭。六横轴节距7.185163m。

以 official15.blend 原件和 queue108 代码加载学17全部原有45.26m i11长墙、东西南立面、东北入口、原根和真实OSM地表，追加真实既有南/北屋面可逆链。Blender 4.3.2 build 32f5fdce0a0a；单线程。原始小fixture 17 collection/395 scene objects。首次apply/save及独立原生 cold 成功：6轴、14名义z带保留、12可见z带、17原始网格精确归档、25北墙原网格未变；84可见宽窗、84窗裙、70设备竖槽、84实际场景玻璃首击。原七轴真实重装重演原四门窗、28旧七轴玻璃、9地面台阶，原42组网格与原24根顶点保留。原北屋面65正击+14凹边+10保留，南屋面54正击+10负隙+7保留，中庭103探针亦独立冷开通过。第二次增强apply/保存成功，旧东、东北、西、南上、南下、西南、北门、东北入口八个旧检查before/after结果逐项一致。云断线发生在增强冷开前，尚未完整增强冷开。原首次冷开及屋面链已确认，禁止误称增强冷开已执行。未做全校总装构建，不代表全校正式发布验证。

集成建议：build_integrated.py 导入 apply_b021_north_axes，在 apply_b021_north_roof(scene,parent,data) 后调用；verify_integrated.py 两处旧北墙入口：readback["B021_north_axes"]=check_b021_north_axes(exterior,active_layers);readback["B021_north"]=readback["B021_north_axes"]["historical_original"]；另一入口 dorm17_north_axes=check_b021_north_axes(exterior,layers);dorm17_north=dorm17_north_axes["historical_original"]，同时最终指标追加 "B021_north_axes":dorm17_north_axes。原检查代码无修改。档案对象无 scene link，假用户保存，名称存档后可恢复，通过几何签名、原材质、原矩阵，finally重建六轴可见状态。

云断线前未获得源文件Git哈希，现根据实际写入的完整源码工具输入逐字恢复文本（多余空行差异可能），远程blob是可重建备份，恢复后需比对并实际重新运行增强独立冷开。

## 最终完全复现实测（补记）
上述增强冷开已于本轮恢复后使用完全相同远程源码实际执行通过：module b966cf6a50dd928f5f19b9785a238322f4ea9734；fixture 2cadd0a7b39a6f9d175e5ac8d10a3042af5b54c8；test ddc92c41e0e65d5832b949418edd1d78b562fd80，均重新计算 Git blob 全等。原北墙检查源 refine_dorm17_north.py 未修改，blob 1e7027187a79c403ad9bdb89dda14b8f62a63bc3。official15 源 SHA256 5b4c9e581eef955a3cc7a785e6095d2de062c0085105476564049c3a55d8f5d4。小 fixture SHA256 8cf16d33113f539e121b4e14ea459b4aaedc7f391072baa7d26169543561f1de；17集合、395物体。候选 result.blend SHA256 f61c43e7b2a0931909ad556b2b30de284750179410a4c82ae8a185a281b8b7b4。固定 Blender 4.3.2 build 32f5fdce0a0a 单线程真实运行。fixture.log blob a7cbab8e409063957d98512ab576df37cc5f3e0a；apply.log blob 3aab4bc8ed8f3594bb2279efb5aa66e06ea5db0c；独立 cold.log blob 813702a7ea0a8e8e0af6246daf0904605ceab64a。三个进程均退出0。程序解析日志 JSON 确认八套旧墙检查 before==after==cold 完全一致，当前六轴与历史七轴结果 apply==cold 完全一致。旧南北屋面及中庭均冷开通过。此最终补记取代此前关于增强冷开未执行的状态，仍不声称校园总装通过或正式发布。

B059相邻楼额外fixture冷开：原321物体、修正后338（17历史网格未链接入场景）；邻楼24网格与28实际探针通过，未改邻建筑，见 test_b021_b059_neighbor.py。
