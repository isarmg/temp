# 学19楼北凹部 i0/i2 两条回墙

本补件只做成府路北凹部、西翼朝东 i0 约9.216m 与东翼朝西 i2 约7.750m 的 Z≥6.44m 中高回墙。B012 / w244249222 未纳入正式 scope 排除表。与原北面 i11/i1/i3、外东 i4、外西 i10、南庭及原东西穿堂各模块独立。原12点足迹、44.75m模型估高、屋顶主体、中北门以及全部近地通行保持。

## 图证和位置

- 校方[089/l](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820808/imgs/mobile_l.jpg)原图2500²，本轮实际下载查看，SHA256 `69265c1d38941e8f91cbe1cb3934bb508e7615c9785bf3eb224b642c3dc1d410`。从成府路西北斜看，图中远侧东翼北正面玻璃向内回折，出现一条窄玻璃转角、深灰竖框及横压边，靠中央凹部为较宽暖红砖面。树、线杆及外墙遮挡低段，不从照片推断其近地洞口。[089/f](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820808/imgs/mobile_f.jpg)、[089/u](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820808/imgs/mobile_u.jpg)本轮原件核对近翼及北街角点，SHA256 `878fc41f8912b5e4f38bd0bfa8e00c91f6a264ce3cfa97892d50f854140e16c9`、`d7681cff47ebcf0d7935e5760d47fb8787a079b16c3281e6ee16842f9106f84f`；同一站点不同朝向不算独立反向实测。
- [东北反向冬照](https://cdn1.kybimg.com/docs/jpg/01/1213cd796f9c1dd2.jpg) / [原图组](https://yz.kaoyan.com/cugb/zixun/13/378339/index_13.html)为之前[东外墙模块](DORM19-EAST-UPPER.md)已实际下载和目检的600×450原件，SHA256 `d7fc6158000fcf78d16178e8b391a5ac978403c728d5fd2b35d9331ecb08255b`。反向可见另一翼玻璃转向和橙砖接面，图小且树枝遮蔽。本轮原链接暂时503，沿用真实前次已读证据，不声称再次获取。不从反向远景精读每个小窗、层数或施工年份。
- i0原边(167.879,327.235)→(168.067,318.021)，i2原边(203.742,318.757)→(203.586,326.505)，两者分别朝东、西，不是面对成府路的三片正面。外北端窄玻璃宽在模型中分别约2.16/2.33m，仅相片透视关系估配，远侧反图清晰度较低；其余可证段为连续暖红砖，不从中央北墙或西外墙复制窗口。玻璃以原北街层际横带接驳，属于造型近似，不代表真实楼层数或玻璃单元逐户测量。反向不清的细部、贴墙设备、屋面独立设备、Z<6.44m全部保持原样。原照片不嵌入。

本次16组可编辑网格涵盖暖红砖立面、两侧窄玻璃折返、深边框、银白横竖梃、深楼际压边和薄顶缘。仅对原“示意门窗”内匹配 i0/i2 且Z≥6.44m的旧面添加可逆局部 Mask；不修改原网格顶点、北面现有玻璃幕墙与低墙。Blender4.3.2实际运行真实 scope 的独立局部12点体和少量仿原占位面，16玻璃、8红墙、6低部无新增探针通过；只停显两片测试上窗，低位与非目标测试面保持；未打开整校，统一装配再读回实际占位数。

集成 `from refine_dorm19_north_returns import apply_dorm19_north_returns,check_dorm19_north_returns`；在原北街和东西外墙完成后调用 `apply_dorm19_north_returns(scene,parent,data)`；统一回读 `readback["B012_north_returns"]=check_dorm19_north_returns(exterior,layers)`。
