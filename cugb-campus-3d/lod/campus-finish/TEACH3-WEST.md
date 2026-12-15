# B008 教3楼｜西端窗墙

沿原教3楼西外墙（B008 / w171762555，约 26.36 m）完整画出三排可见窗、两窄端和四个宽轴。新增 162 个可编辑网格，保留与南面同材质同标高的腰线、深灰石基和檐边；可编辑构件包括窄窗、宽窗下裙、真实窗梃、落水线和红砖肋。**不改北院、东北侧入口、两处南门、校徽或周边园路。**

## 依据及墙面认定

- 校方全景 [015/6664903 b](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820734/imgs/mobile_b.jpg) 从西北角见西墙近端窄窗、后方宽窗裙和深色管线；图中写楼号的近侧短折面与本次西墙垂直，不在西墙上重复放楼牌。到同一机位的 l/b 重投影 yaw 206°、pitch 7°，水平视角 74°可以连续看清这一转角。
- 校方全景 [017/6664901 b](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820736/imgs/mobile_b.jpg) 从西南一侧在大石碑背后复核远端窄窗、垂直砖肋和石裙；校方[校园建设处 2022 图文](https://xyjs.cugb.edu.cn/c/2022-09-21/766575.shtml)的[改造后教3近照](https://xyjs.cugb.edu.cn/upload/resources/image/2022/10/12/209133_700x400.jpg?r=1665547545258)有相同石碑、转角、檐和立面分缝，确认并非教4。东北侧阶门属于[016 已核入口](TEACHING-CORNERS.md)，不复制到西墙。
- 自西北角沿墙至西南角采用 2.19/6.24/10.46/14.57/18.74/23.39 m 六个建模轴心；基于教3的两张斜向照片视觉拟合，未套教4等距轴或替代测绘。三排仅指本墙可见窗口。玻璃与暗止口表现实景深浅，不贯通旧墙；没有嵌实景图。北侧凹院在 015/016 只见边缘，有遮蔽，现有示意**不作实证**，本轮未动。

## 复现和验收

集成函数 `apply_teach3_west(scene,parent,layers)`，新组标识 `B008西端窗墙实景`，重开检查 `check_teach3_west(scene,layers)`。所有构件是原楼子对象，有自己的可编辑网格。正式 v47 上，西墙 152 个预探测点全是原裸墙，因此无需隐藏或删除新发现旧窗口；已有示意附件维持其状态。

```sh
F=lod/campus-finish
L=lod/conference-east/scope-layers.json.gz
blender -b previous.blend --python-exit-code 3 -P "$F/refine_teach3_west.py" -- "$L" teach3-west.blend
blender -b teach3-west.blend --python-exit-code 3 -P "$F/check_teach3_west.py" -- "$L"
blender -b teach3-west.blend -t 2 --python-exit-code 3 -P "$F/render_teach3_west.py" -- "$L" preview 24 1040
```

v47 原楼 84 个对象裁出，完成新文件生成和重开：36 个玻璃点、36 个窗框点、18 个窗台、8 个石窗裙收边、33 个原墙贴合点、24 个石带及落水管探测均通过。正视图由独立单楼校验场景生成，无树木遮挡；总装的校园环境和相机不变。已保留原 B008 部件本身的网格、材质、标签和可见性；整景同时复核东西范围及已有南北入口邻侧的几何影响。
