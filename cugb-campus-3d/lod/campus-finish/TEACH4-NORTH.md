# B029 教4楼：北凹中段三跨

仅改经管学院（教4楼）北凹墙中间的一段（模型内沿北向凹墙约 10.19–24.37 m，不是测绘）。旧稿套了十组通用四排窗。现场这一段是深色近地窗和上面两排暗框窗，浅石横带更高，上下两道窗裙大小不同，均有切角微凸边。将这三跨恢复为独立浅窗龛、灰玻璃、浅石边与窗台、宽窄两种切角裙板。周围仍沿用旧模型，不把整北面或两个返回翼视作已完成。

## 取证

- [官方全景](https://www.cugb.edu.cn/qjxy.jhtml) 013 / 6664905 的 [f](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820732/imgs/mobile_f.jpg) 和 [u](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820732/imgs/mobile_u.jpg) 面：学校热点“教4楼”指向庭院北立面。树缝之间能读出暗色高窗，上部大切角边、下部窄切角边、基部窗和前凸横带。左右两端树遮，不定门牌、精确跨数、内门。
- 同一校园 012 / 6664906 的 [l](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820731/imgs/mobile_l.jpg) 和 [u](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820731/imgs/mobile_u.jpg) 面从西拐角看向同一北凹墙，可核窗裙上下比例与凹院折返，不拿西门路径重建中部。013 与 012 是两处摄位。
- 对两处图校形，按旧模型北凹边与原檐高视觉配比。照片没有嵌进 Blender。不修改原用地、总高、地坪、南面、西端、东南窗及既有门。

## 复现

在既有教4各组件之后调用 `apply_teach4_north(scene, parent, layers)`。三个新增可逆布尔将浅窗龛限定在中段，并且只从旧腰带切走冲突的中段；旧窗网格按完整部件局部遮罩，旧数据仍可关闭新组件后复显。无穿透原楼体的大洞、无室内猜测。由 Blender 原生网格组成、无外部贴图依赖。

`check_teach4_north(scene, layers)` 检查三跨九窗的几何深度和玻璃位置、窗裙实物浅浮雕、关闭后旧窗和旧腰带仍在、北侧两端及其他逐边探针结果未变。
