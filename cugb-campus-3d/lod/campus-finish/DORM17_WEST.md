# 学17楼 B021｜西长墙实景复核（i10）

这次只处理约 39.34 米宽的西长墙，不重复覆盖已完成的北长墙/东长墙、南长墙、西南入口及四个折面。足迹 w299166889、既有主楼网格、屋顶、蓝白楼牌的四件独立对象、道路和其他建筑均保持原样。旧西长墙网格可逆隐藏，不磨平或删除原学17基座模型。

## 对照证据

- [校方学17楼页面](https://www.cugb.edu.cn/xyfg2/39116.jhtml)：确认楼身、两侧暖赭窗列及灰色西南阶退转角属于同一建筑，明确北、东北、西南入口分别设置。
- 校方全景 092（6664826）[右面](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820811/imgs/mobile_r.jpg) / [上面](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820811/imgs/mobile_u.jpg)：深灰石墩、高竖窗、窗上暖色短楣、低位蓝灰绿通风格栅、暖棕三条腰肋、折角玻璃和深灰金属百叶。
- 校方全景 093（6664825）[右面](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820812/imgs/mobile_r.jpg)：交叉确认窗位、石墩、下方排气格栅的分格，以及靠西南折角处高竖窗变体。校方全景 094（6664824）[右面](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820813/imgs/mobile_r.jpg) 是灰折角及楼牌的定位锚。
- 坐标、层间距、重复组窗和立面色值为配准估值，不是测绘数据；旧楼牌未重新描字。不推断格栅背面、遮挡外机、通风井内部或南侧未验立面。

## 运行

将模块和检查器放在 `campus-finish/` 下，使用既有样本路径：

```sh
blender -b 地图基线.blend --python-exit-code 4 --python refine_dorm17_west.py -- ../conference-east/scope-layers.json.gz 学17西墙测试.blend
blender -b --python-exit-code 4 --python check_dorm17_west.py -- 地图基线.blend 学17西墙测试.blend ../conference-east/scope-layers.json.gz ./西墙静态检查
```

整体生成在 `apply_dorm17_east` 后调用 `apply_dorm17_west(scene,parent,data)`。
集成验证调用 `check_dorm17_west(exterior,layers)`；独立检查另重开前后两份完整场景比对保留对象矩阵、可见性、门窗遮罩和网格计数。图片素材只作为现场参照，不植入 Blender。
