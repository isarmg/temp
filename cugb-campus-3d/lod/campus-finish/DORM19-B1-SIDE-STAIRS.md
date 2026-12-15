# B012 学19楼 · 南门 B1 两侧可通行起步口

用户已确认两边都是 L 型，先竖后横。之前只从第一跑踏面开始检查，未验证游客是否能从广场走到首级。旧模型两侧石立柱会挡住试图贴到墙太近的人，旧首级离墙太近也夹出不足的转身空间。

校方 [075 横向照片](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820794/imgs/mobile_r.jpg) 与 [076 左面](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820795/imgs/mobile_l.jpg)、[076 右面](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820795/imgs/mobile_r.jpg) 分别可对照护栏外端及庭院地面。保持朝广场的真实防落差护栏，入口取护栏外端和靠楼完整平地之间的方向，不从正面栏杆中部跳下。外侧底口保留局部护栏短回边，不跨入口。非建设图，精确走向、净宽和五金细部为视觉估配。

模型仅向外挪西/东首级约 0.40/0.39 m，沿原方向让出齐平起步坪并退开首跑扶手头；三个踏步、90°转角实体平台、十级沿墙后跑与旧 B 层低平台仍原标高及方向。几毫米齐平起步铺面没有挖掉下方原庭院地板；只切两条真正下降的梯井。没有挪原南门石立柱、正中八级上行、通往门台的栏杆、两侧架空或机动车口，没有新增地库内部。

以 Blender 整场从普通广场地面起步进行两路脚底支承和连续人体净空复验，直到着地第一阶：约 **1.81 m 人体高度**与 **0.54 m 肩宽**，不是 1.81 m 通道宽。分段模拟抬足越过首级边再落脚，其余部位测试侧移与净高，直冲落差的负例仍被原护栏挡住。以旧模型上的摄高、净空或图像结论不得替代现场核查。

入口与原模块完全同名：原 `apply_dorm19_b1_side_stairs(scene,parent,layers=None)`、`check_dorm19_b1_side_stairs(scene,layers=None)` 不新增集成调用。替换同名 Python 两文件后从生成入口重建。
