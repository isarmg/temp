# 中北门 · 门具示意开启态

在中北门石构门楼之后补充实照可辨的日常器具，并与建筑资产分开。没有给门洞虚构一整扇堵死的大门。中北门点与正常道路/人行通道均不改，东北门不动。

- [校方全景](https://www.cugb.edu.cn/pano/qjxy/b/) 088 / 6664830 l 为校内往北：黄边短岛中央有深脚暖灰金属框和玻璃的小岗亭，两边可辨细横抬杆；对照[2022校庆照片](https://bm.cugb.edu.cn/70xq/upload/resources/image/2022/09/23/207783.jpg)及[2025校方冬景照片](https://www.cugb.edu.cn/u/cms/www/202512/152131510f42.jpg)，中央岛与双臂多时点存在。
- 089 / 6664829 f、l 为街面相邻角度：双侧可辨银灰X形剪叉栏，一侧拍摄时伸出、另一侧在边缘收拢；[2023带坐标街面](https://commons.wikimedia.org/wiki/File:North_gate_of_CUGB_(20230206132054).jpg) 有车辆正在经过。不同照片闸位不同。本次两臂竖起、剪叉挨边收折只是允许通过的静态可编辑构型，不是当前常态证明，不模拟控制逻辑。
- 车亭置门柱以南，模型黄岛约1.39×2.63m，薄框玻璃亭、抬杆、双侧剪叉均为相对比例拟合（不是现场量尺）；不造不清楚的小字、设备型号、临时告示、街侧额外临时岗亭或关闭时整片墙。原石构门楼及石狮不改。
- 重新打开Blender，用只含固定石门的包围树独立验证门梁下净高，再用含全部五金的场景验证两侧实际可走区域。中心窄岛是有意占用正中，不再把穿过中岛的中心线当作空路。模型经过坐标级横纵穿越检查，不做真实现场合规背书。

入口 `apply_zhongbei_gate_hardware(scene,parent,layers)`，放在中北门石构模块之后；可在银杏之后调用，一次即可。无需字体、纹理外部依赖。独立复现：

```sh
F=lod/campus-finish
BASE=/path/to/gate-integrated.blend
NEW=/path/to/gate-hardware.blend
blender -b "$BASE" -t 3 --python-exit-code 7 -P "$F/check_zhongbei_gate_hardware.py" -- baseline /tmp/gate-hardware-base.json
blender -b "$BASE" -t 3 --python-exit-code 7 -P "$F/refine_zhongbei_gate_hardware.py" -- "$NEW"
blender -b "$NEW" -t 3 --python-exit-code 7 -P "$F/check_zhongbei_gate_hardware.py" -- final /tmp/gate-hardware-base.json
```

本次独立重开：基底4,867个对象全部保留且网格/可见性/矩阵一致，22场景不变；新增123件可编辑五金网格。裸石门梁底约4.844m，装五金后的开启态双车道各验证2.79m宽、从0.17至4.72m高（1100条往返射线），两侧步行带各验证1.13m宽、到2.27m高（336条往返射线）。这些数值是模型净空取样，不是现场实测或法规验收。
