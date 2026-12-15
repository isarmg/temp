# B005 篮球馆 · 2026 版地板校徽

馆方[2026年3月新照片](https://tyg.cugb.edu.cn/upload/resources/image/2026/03/24/301499.jpg)在篮球馆上层拍摄，拍得中心为蓝白的现行 U 形校徽，旁边两段白色场地中线在徽缘结束，**没有另外加白色运动圆圈**。早期[全景 81848569](https://www.cugb.edu.cn/pano/tyg/)的 d、r 面显示旧圆形地球、地质锤与1952，它只用于核对时相差异和保持场地布局，非现状装饰。2026 图片面向挂国旗的对侧看台（同全景 l 一侧），故模型从 −Y 向 +Y 看中文正读；不因摄像取景改变朝向。

- 以场地现有 28×15m 锚、边线透视估计，校徽主型约宽 3.60m，居中，非现场测量结果。
- [学校官方矢量](https://cms.cugb.edu.cn/vis/upload/resources/file/xhgf/12.ai)用于完整蓝形、白字和校名比例，另补实照所见不透明白薄描边及白色中心底漆；不使用照片纹理、不粘贴赛事水印和横幅。图形均为原生 XY 平面网格、薄漆层，不改馆内墙、球场线色系或其他20个公开体育馆视点。
- 集成：体育馆 append 完成后导入 `refine_gym_crest_2026.apply_gym_crest()`；重开后调用 `check_gym_crest()`。共用校徽生成依赖 `campus_crest.add_crest`。单独在总装上用 `blender -b base.blend --python-exit-code 7 --python refine_gym_crest_2026.py -- --helper-dir PATH --out check.blend --preview gym-crest.jpg`；重开参数改 `--check`。
