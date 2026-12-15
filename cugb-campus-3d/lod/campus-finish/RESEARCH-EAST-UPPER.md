# B010 科研楼｜东返上部南段

只处理科研楼朝东外墙上部、从东南角往北约 16 米的近段。依据照片恢复五处清楚可见的窄窗、近段竖向石肋与后退暗槽，36 个原生网格。屋面、南面、北墙、东面未判明的北段、西面、东南近地三组底窗及园地不改。**没有实测整面石肋数；五道近段石肋及其约 2.05m 的节奏是视觉估配，不是每道石肋的精测复刻。**

## 证据与边界

- [校方科研楼建筑介绍](https://www.cugb.edu.cn/xyfg2/39108.jhtml)的[原图](https://www.cugb.edu.cn/u/cms/www/202008/18092041bqqs.png)右侧是从东南转角往北的东返。原图 560×420：近角窄窗沿微倾列约在 (446,45)、(454,96)、(457,121)、(462,154)、(466,187)；灯和枝桠遮蔽处不另计窗。窄窗往北有较连续的浅石立肋、下接原基座腰线，不能把原来东西镜像的离散排窗当实证。
- [071/6664847 l](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820790/imgs/mobile_l.jpg)与[同站 u](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820790/imgs/mobile_u.jpg)核对朝向及南墙转角。东面高处投影（yaw −66°，pitch 47°，水平视角 65°）部分过曝并被树盖住，不能补全墙的轴数和内部。074 只有西端很窄的轮廓，075 看东时学19挡住；未找到可识别整幅北墙，本轮保持其原示意。东南基座三组原窗沿原 [科研楼东侧与北侧园地](RESEARCH-GARDEN.md) 复现，不再动。
- 截面深浅、高度及方位是在项目原墙坐标中以照片对齐，原石屋顶不改。窗用可编辑靠墙暗衬和石返，**没有通过原室内或打穿原墙**。实景照片未贴图或打包。

## 旧示意恢复

新增集合为 `B010 · 科研楼 | 东返上部实证南段`。四个原本同时包含东西两面的旧对象，全都没有全局隐藏：可开关的同名 `东返南段局部遮罩 · 恢复旧件可关闭` 只剔除本段的 68 个独立盒体，保留原始顶点、面和材质。恢复到旧显示时，同时关新增集合的视图/渲染，并禁用上述四个遮罩修改器的视图/渲染；回到新显示时两者一起打开即可。遮罩不删除老对象，也不影响远端或西面。

安装 `apply_research_east_upper(scene,parent,layers)`；重开 `check_research_east_upper(scene,layers)`。从 v48 裁出含原科研楼 170 原件的验证场景走实际生成与重开，核四个有遮罩对象的形状：408 个精选面按整盒消隐，西面 120 盒和东侧北段 52 盒逐面坐标完全不变。新区 20 条窗框/暗部、25 条石肋面、12 条暗槽和原东南三窗专项射线通过。

```sh
F=lod/campus-finish
L=lod/conference-east/scope-layers.json.gz
blender -b previous.blend --python-exit-code 3 -P "$F/refine_research_east_upper.py" -- "$L" research-east.blend
blender -b research-east.blend --python-exit-code 3 -P "$F/check_research_east_upper.py" -- "$L"
blender -b research-east.blend -t 2 --python-exit-code 3 -P "$F/render_research_east_upper.py" -- "$L" preview 24 865
```

局部预览从单楼校验场景的东南方向看，新段与保留的北段能区分；场景的原绿化、路面和镜头都没有改。
