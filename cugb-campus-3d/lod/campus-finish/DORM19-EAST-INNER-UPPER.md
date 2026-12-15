# 学19楼东内返上部：九排三组成对白框与深灰投影带

此批只更换 B012 / i6 同一内返已经有实景的上部，不替换刚纠正的下三排，也不替换南中墙（i7）转角外露方格。用同一块 [076/f](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820795/imgs/mobile_f.jpg) 、[076/u](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820795/imgs/mobile_u.jpg) 、[076/r](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820795/imgs/mobile_r.jpg) 完整拼合，上部透视读数显示 9 排、每排三组分开的短白框；[077/b](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820796/imgs/mobile_b.jpg) 不同机位证实较低的上窗几排确实是暗裙上下、非悬空大玻璃盒。

每排六扇短玻璃均内缩入连续深灰竖格，中间的暗柱保留实面。下裙有薄横条，原长期示意的 404 个过大的玻璃、亮白挑板和假窗零件是可逆停显（跨界仅裁重叠部分），没有删除原对象。窄褐竖带继续到檐下，不作为新玻璃；约 12.313–44.647 m 仅指现模型中视觉估配。屋面不移动，遮挡的内角立面待另做证据模块。

`apply_dorm19_east_inner_upper(scene,parent,layers=None)` 接已经通过的东返低段。`check_dorm19_east_inner_upper(scene,layers=None)` 拿整场实件能重开查出 54 窗、324 首可见玻璃深位、324 暗底/背腔、81 暗中柱、2,711 外侧控制。原东/西返、南门、西南和两段架空照验。

旧过梁验收不用恢复假窗：一个高段停止显示后可让存放旧低窗的材质网格成为空的，允许原 BVH 为空时进入原有「明确逐组停显且确有相邻实窗」分支。10 个真实上承层替代窗口和 42 道原过梁光线仍必须实际通过；不是跳过空旧件。
