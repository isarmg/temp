# B011 综合教学楼（教13）｜西侧上部挑廊

西门上方原来只有 3 道低层外廊。现在沿同一西墙补上 5 道挑板和砖裙，合计 8 道。新增的最上 4 道分别做了金属竖栏及回折扶手；从下往上第 4 道只确认到板底和边缘，未补被树叶挡住的栏杆。这里的编号只数挑廊，不是楼层号。**西侧背墙、屋顶和整栋楼并未全部核实。**

## 校方实景依据

以下坐标为各 2500×2500 全景单面上的大致像素位置，原点在左上，不是测绘尺寸。实景图仅用作比对，不打包入模。

- [073/r，6664845](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820792/imgs/mobile_r.jpg)：西北转角可见教13标识、西门及三道已建廊。底面转角约在 x=2025、y=930 / 660 / 391。再向上一个层距，树隙间还能辨出另一道灰色板底与浅灰蓝砖边，不能把其上方叶隙当作可数的竖栏。[073/u](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820792/imgs/mobile_u.jpg)也有大面积树冠遮挡。
- [012/b，6664906](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820731/imgs/mobile_b.jpg)：从森园一侧看向西南角，x≈128–178、y≈25–575，紧贴[已经复核的南窗和空调外机](TEACH13-SOUTH.md)。从上往下先有一条薄檐，再有 4 道带短回栏的外挑板端，砖裙大致在 y=145 / 275 / 409 / 544。薄檐不计作第 9 道，也不据此补屋面。
- [002/b，6664916](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820721/imgs/mobile_b.jpg)：另一取景点向东看。x≈180–460、y≈475–825，侧端高墙旁能看见上部水平廊带，向南在实墙处收住。它用于定位边缘及层间关系，不足以逐一复原背面的门窗、墙上圆形构件或全部栏杆。 [学校介绍](https://www.cugb.edu.cn/xyfg2/39114.jhtml)只用来复核楼栋身份和层数，没有按东廊形制镜像填充。

## 模型范围和复现

沿用 [西门原有三道廊](TEACHING-13-WEST.md) 的 w244249221 西立面、材质与 3.20 m 层距。沿墙由北向南取 3.40–27.35 m，挑出约 2.235 m，新增板顶高程为 14.75 / 17.95 / 21.15 / 24.35 / 27.55 m。遮挡区的连续跨度、边缘厚度、构件截面及栏杆间距均为与既有 3 道对齐的模型估值，不代表逐段测量。没有新增灯具、遮罩、假窗、标牌或入口，也没有打开原本关闭的示意窗层。

- 组名：`B011 · 综合教学楼 | 西上廊可见段`。18 个独立原生网格，按层拆成楼板、回边砖裙及可见的竖栏和横栏。各组件有独立局部原点，均归到原 B011，隐藏整组即可恢复原效果。
- 装配：在已有西门和下三廊之后调用 `apply_teach13_west_upper(scene,parent,layers)`；验证 `check_teach13_west_upper(scene,layers)`。不重复应用在已经包含此组的版本上。
- 从包含原低层廊的输入独立复现，或直接对已含新组的总装执行后两步（项目根目录）：

```sh
F=lod/campus-finish
L=lod/conference-east/scope-layers.json.gz
blender -b previous.blend --python-exit-code 3 -P "$F/refine_teach13_west_upper.py" -- "$L" west-test.blend
blender -b west-test.blend --python-exit-code 3 -P "$F/check_teach13_west_upper.py" -- "$L"
blender -b west-test.blend -t 2 --python-exit-code 3 -P "$F/render_teach13_west_upper.py" -- "$L" preview 20 716
```

在 v44 总装内存中检查并用该楼单独重开：B011 的 228 个原对象均保留，未改顶点、面索引、位置和原材质指派；60 次板顶、30 次正面和 30 次端部射线均通过，528 根竖杆逐根校验上下接触。回归通过北门楼牌、北门玻璃、北东各八级台阶、西门五级台阶与坡道、原三层西廊、东八层外廊和南墙七套窗。局部预览只临时调整相机及日照，不回写总装。
