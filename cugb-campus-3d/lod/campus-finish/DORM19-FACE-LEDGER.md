# 学19楼 B012 / w244249222：按面关闭缺项

原12点足迹与 OSM 换算檐高 44.75m 保持不变。立面窗排和地下空间不是楼层测定。i 序号对应原环的 `polygon[0][i] → polygon[0][(i+1)%12]`。北、西、南、东不能用同一套窗或门补齐。

| 方向与对象 | 已建、可核实场景 | 尚未完成 / 不应补猜 |
| --- | --- | --- |
| 外西 i10，中北路一侧约46.55m | 本批按[078 f](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820797/imgs/mobile_f.jpg)、[078 u](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820797/imgs/mobile_u.jpg)、[088 r](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820807/imgs/mobile_r.jpg)、[088 u](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820807/imgs/mobile_u.jpg)对看，覆盖整长的中高外墙：暖赭砖竖间隔、上部深灰凸阳台与蓝灰封窗、下部白框普通窗、原架空范围外可见深石基。南段保留橙砖端墙，中西底部保留上一版真实贯通洞与原方柱。 | 靠中北门的北端低带保留原简模；[088 f](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820807/imgs/mobile_f.jpg)和088 r确可辨车库出口和入口两蓝牌，少了洞口外缘正视尺寸和坡厚。不用低石窗复制过去，不添虚构门、地库坡台或标牌。 |
| 北 i11、i1、i3、两侧回墙 i0/i2 | 089官方外街与反向冬照已对照：两端北翼玻璃幕墙与中央凹段暖砖低窗、百叶、上带青灰窗。 | 两个近正交回墙仍偏粗；要另校准转角橙砖折面与未证的窗位置。北沿墙挡住地面，未做北门或车库。详见《DORM19-NORTH-STREET.md》。 |
| 南外两翼 i5／i9、凹庭 i6/i7/i8 | 官方 075、076 等支持凹庭内白窗、砖墩与开敞条带，南庭中央暗石玻璃和两底部通廊已建；有证时开放真实东西穿堂并保留柱。 | 外翼端只覆盖部分能见段，不把照片裁边外的位置说成已测。实际南庭入口外有门罩/小门，旧北地早期模型仍有粗件，未补新造型或未读清门牌。 |
| 东外长墙 i4 | [冬季反向旧图](https://cdn1.kybimg.com/docs/jpg/01/1213cd796f9c1dd2.jpg)清楚显示成府路端近前边大块暖砖和封窗阵列；与089官方全景和北面幕墙连接关系交叉定位，证据不是南庭。原东部穿堂开口已按内向076等保留。 | 东长墙其余仍粗。冬照具体拍摄日期与当前东外底层、护栏/门/临墙距离未核；后续应保留可确证上部再分别验证近地，不能跨走廊新画墙或猜门。 |
| 屋面、楼顶设备 | 仰角 078u、088u与冬照足以确认最外檐带、翼端轮廓及不同外墙接合，不足以看完整屋顶。 | 原估屋顶不改，不补水箱、设备、正式屋顶高度或功能房。 |

集成 `apply_dorm19_west(scene,parent,data)` 需在既有 B012 南面/开洞/过梁/北街面之后。只新增 i10 的可编辑面块与少量兼容遮罩；不修改原棱柱、原门洞刀体、摄像机等。验收 `check_dorm19_west(scene,data)` 检查西面可见窗与通廊无补墙，并读回原北面、两端围合与八十根真实贯通射线。
