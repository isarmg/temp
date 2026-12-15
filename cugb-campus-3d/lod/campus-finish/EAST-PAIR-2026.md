# 东1楼 / 东2楼 · 2026 新通道照片可见范围

校方[2026年9月后勤综述](https://hqjt.cugb.edu.cn/c/2026-09-04/856787.shtml)明确说明东1、东2楼周边拆除平房、新建东西向通道和新增部分绿地。[原文内“通道(1)”照片](https://hqjt.cugb.edu.cn/upload/resources/image/2026/09/08/314475.jpg)是本轮唯一正向外观证据，不把更早的2023全景当作当前正面。

照片向东，左为[东2楼 B059](https://www.openstreetmap.org/way/743552440)南面，右为[东1楼 B064](https://www.openstreetmap.org/way/980542745)北面：左后方可见学17楼高层，且东西轴前方两座外折角与 OSM 足迹相互对应，分别是 B059 向南和 B064 向北伸出的东端翼。两侧照片都是三排窗，暖橙红与深红的外墙颜色受日照影响，并非现场色卡。可见银白窗框、深灰屋檐、浅灰勒脚及外机；照相机以东/离开廊道后不作其他立面或室内的还原。屋体原足迹和 ID 保留，根体底面接地（−0.027 m），不改变改造后三排窗对应的估计屋顶标高；9.8 m 檐高、窗跨、空调布点、檐口厚度、主步道约 4 m 宽与窄绿带为视觉估设。照片不能识别具体历史小屋地图编号，本组件不删除任何平房候选，也不改现有道路对象和树；新通道两侧加入照片可见的近似乔木和近处草地，不摹写实际树种、坐标或绿地外边界。主步道只建照片可辨的浅色铺装、两道低路缘和近侧绿条，不推算两楼其他出入口或整个绿地边界。

## 复现与验收

总装调用 `apply_east_pair(scene,parent,data)`，依赖 `build_blender.py`、`build_east_gate.py`、`refine_teaching_1.py`；静态 `VIEWS["east-passage-2026"]`。单独使用 `blender -b base.blend --python-exit-code 7 --python refine_east_pair.py -- --lod PROJECT/lod --layers PROJECT/lod/conference-east/scope-layers.json.gz --out east-pair.blend --views east-passage-2026`。重开验收 `check_east_pair.py -- --layers …`。原图仅供私下对照，不烘焙、不嵌入、无人物素材。

最终总装将通道、低路缘和草地的底表统一嵌入既有地面，消除原铺面边缘露出的黑缝；上表面、廊道原尺度和树冠保留。
