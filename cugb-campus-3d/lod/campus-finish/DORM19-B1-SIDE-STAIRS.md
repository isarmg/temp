# B012 学19楼 · 南门两侧下至 B1 的 L 形楼梯

**实景走向采用现场反馈确认的绿箭头。** 南门外面向楼，先从左右两个外端向北下楼，转 90°，再沿南墙向中间下楼。西梯第二跑向东，东梯第二跑向西。原先“从中部朝南下、再往外下”的方向不再使用。两跑都是实际下降的踏步，不是平地上的绕行箭头。正门中央八阶仍然向上，西侧 B2 车口仍为北出南入。

校方 [075 侧面](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820794/imgs/mobile_r.jpg)、[076 左面](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820795/imgs/mobile_l.jpg)和 [076 右面](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820795/imgs/mobile_r.jpg)用于比对庭院、银色护栏与主门；被遮挡的梯井几何不能由这些照片实测。模型把两处起步口留在架空通廊以内，以免切进通廊。沿用约 2.02 m 总落差及 13 级，拟合为 5 级、转向平台和 8 级，宽约 1.4 m。级数分配、净宽、精确定位、落差及栏杆细节均为模型估配，非测绘或施工数据。B1 下平台止于室外，不臆造室内门和地库连接。

- `refine_dorm19_b1_side_stairs.py` 的 `PLANS` 分别定位两侧。局部 X 正向东、Y 正向南、Z 正向上。梯井用两片独立闭合刀体可逆裁切地表与底板；井沿折线栏只在上口留出通路，斜扶手跟随两跑。
- 集成入口仍是 `apply_dorm19_b1_side_stairs` 与 `check_dorm19_b1_side_stairs`。Blender 重开后，从庭院经两跑到 B1 平台逐级读取实际落差与方向，同时检查脚底支承和移动人体净空（约 1.81 m 高、0.54 m 肩宽）；另测两入口无横栏、临空侧防护、原地面及架空柱廊、主门八阶。相关检查仅用于模型穿插与连通性复核。
