# 学19楼：西南折角的低墙与楼号牌

此批是 B012 / w244249222 **西南端最靠道路的折角**，不是南门和已有东西返。校方 [077/b](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820796/imgs/mobile_b.jpg) 贴近折墙、[078/r](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820797/imgs/mobile_r.jpg) 从西南交口回看。此处是通到地面的暖赭色实墙、细水平暗缝、靠内端只有一列窄窗；旧模型底部大段深灰勒脚和拐角顶喷出的多跨白框与照片不符。只替换这一面的下 14.445 m，可辨低四扇做成浅凹深窗，墙脚落到现有地面。标高、间距、收缝宽度、搁板深度是影像估配，未重定地面和总高。

[078/f](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820797/imgs/mobile_f.jpg) 的蓝白两色牌在同一折角的**西向**墙，不贴到南墙上。两排仍可编辑的文字实读“学19楼”和“19”。小符号仅有可辨白环线；这是 2023 年旧视角，不套用新版徽芯，不猜极小的下方字。保留上段旧示意、西面现有其它窗、北面、道路、现有架空和连接对楼的灰廊桥现状。

建模保留旧原件。原底座和冲突的 85 个窗口/层线块按顶点组可逆停显；真窗用同一小刀对原体量、旧砖与新增局部表面做非破坏差集，面上并无填死的假开口。新字体是 Noto Sans CJK SC Bold 的四个字形子集，可用 `make_b012_west_address_font.py` 重建，复用此目录现有的 Noto OFL 声明。

实物重开：原南门 16 条开门视线、原两架空区 80 条双向光线、东返 9／西返 18 洞仍过。西南新段验 4 洞/24 窗深、4 浅窗台、110 实墙探针、10 落地、30 折角衔接、两组正确字形朝向和 2,677 范围外控制。总场 6,751→6,769，除极小可逆操作范围外 6,739 老件模型签名未动。

`apply_dorm19_southwest_lowwall(scene,parent,layers=None)` 与 `check_dorm19_southwest_lowwall(scene,layers=None)` 放在两内返之后。关闭本集合与三条同名 `B012 · 西南折墙实见浅窗`，以及旧件的 `B012 · 西南折墙旧贴窗与灰座停显` 可看回旧图。此段并非整栋完工。
