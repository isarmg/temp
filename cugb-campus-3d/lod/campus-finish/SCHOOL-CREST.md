# 学院路校区 · 校徽落位

这不是把同一图案贴在每栋楼上。2021 年以后陆续更换的新版盾徽与建筑上仍保留的旧圆徽应分别处理；照片、网页页头及活动围挡上的图案不是同一个证据层级。

## 蓝白楼号牌

| 点位 | 现场来源 | 处理 |
|---|---|---|
| B009 教2楼，南面转角 | [校方揭牌照](https://www.cugb.edu.cn/u/cms/www/202211/071903241z2s.jpg) | 蓝牌右端白色盾徽，按实拍小比例 |
| B008 教3楼，南面号牌 | [校方揭牌照](https://www.cugb.edu.cn/u/cms/www/202211/07190356e569.jpg) | 白反色盾徽，不遮中文、英文或楼号 |
| B008 教3楼，东北侧门 | [学校全景 016 面 b](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820735/imgs/mobile_b.jpg) | 同套小盾徽，原门牌大小和活字不变 |
| B029 教4楼，南面转角 | [校方揭牌照](https://www.cugb.edu.cn/u/cms/www/202211/07190413rzn1.jpg) | 区别于经管学院自身标志 |
| B011 综合教学楼，北主雨棚西端柱 | [学校全景 072 面 f](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820791/imgs/mobile_f.jpg) | [教13楼和右侧 13](TEACH13-NORTH.md)，白色徽位按同期官方盾徽补齐；不是屋顶椭圆构件 |
| B010 科研楼，南墙东侧石柱 | [学校全景 072 面 b](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820791/imgs/mobile_b.jpg) | [东牌原位精修](RESEARCH-EAST-SIGN.md)，保留西牌，内纹按同期规范；不新增返墙挂牌 |
| B019 教12楼，西北侧门 | [学校全景 074 面 b](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820793/imgs/mobile_b.jpg) | 徽位可见；精确内纹从同批号牌推定，不能从这张全景单独读出 |

不覆盖未核验的银色院牌、临时横幅、校医院医疗十字、东门独立校名或馆外铺装。不把教13楼屋顶椭圆构件当作校徽。

## 复现

- 校徽图样对照[学校视觉识别系统](https://bm.cugb.edu.cn/vis/c/2017/05/22/493361.shtml)以及[2021 年新版发布](https://bm.cugb.edu.cn/70xq/c/2021-11-07/759953.shtml)。识别系统文章页 URL 有旧日期，但 `校徽.ai` 附件实际内容为新版 U 形结构，非旧圆图。
- `prepare_cugb_crest.py [可选本地12.ai]` 对学校公开附件先核 SHA-256，再用 Poppler `pdftocairo` 将页面路径转换为模型坐标。仓库不放官方原始 AI、PNG 或实景图；只保留可离线生成场景的归一化建模曲线。校徽权益归学校；此处用于还原特定实景，无官方背书。
- `campus_crest.py` 生成原生可编辑网格，区分主体与反色细节，不需要贴图。校徽的实景尺寸均为估值，不是量测或标牌施工数据。
- `check_school_crest.py` 重开总装校验首批五处徽标的宽度、朝向、材质、平面厚度和四象限无遮挡，原牌面文字仍可编辑。
