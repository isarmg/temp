# 西操场西南室外攀岩壁

## 实景与落点
- [2026-12-07校方雪景](https://www.cugb.edu.cn/dgsh/52980.jhtml) [原照片 07172330rntb.jpg](https://www.cugb.edu.cn/u/cms/www/202612/07172330rntb.jpg) 明确显示高大的浅米、蓝绿灰斜带岩壁，低左折檐、较高右折檐，面上分散彩色岩点，且墙后被树遮蔽。未复制模糊的壁顶校徽、运动员或周围围网。
- [校方攀岩场历史介绍](https://www.cugb.edu.cn/xyfg2/41242.jhtml) 明确2013年由原18米改为15米，并将原造型板改为平板造型；模型主岩壁采用15米作为已发表规格，不把2013文献当作2026施工测量。[2026-07-31政府采购维修成交公告](https://www.ccgp.gov.cn/cggg/zygg/cjgg/202607/t20260731_27047554.htm) 证明当年体育场攀岩设施与场地维修项目，不能从中推具体实施几何。
- [人民网2014年现场报道](https://edu.people.com.cn/n/2014/0809/c1053-25434137.html) 直接说明该高壁位于学校体育场西南角。当前 Esri World Imagery 原生19级拼片 [198507/431580](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/19/198507/431580)、[198507/431581](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/19/198507/431581)、[198508/431581](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/19/198508/431581) 见西操场南端西侧独特浅色折角屋面及向北高壁阴影。用本项目 UTM 原点与体育场足迹交叉定位到约 x200–225/y−93..−111 m，模型中心取 (213,−100)。未将当前影像发布版本当真实拍摄日期；实际宽度、屋面外缘及前后位置为视觉估配。
- 根代理核查最新 scope 的61建筑、79道路、15场地面：候选区域 x195–230 / y−116..−86 无任何记录的 bbox 重叠；本模组再以实际保留 scope 306点检查校内且不入原建筑、道路、场地范围。没有恢复裁切区。

## 外部模型
12个原生可编辑 Mesh：约18m宽的浅米壁面独立厚度，蓝、黄绿、灰、右下绿四个浅面板、左右两段薄折檐、五个装饰点色组（总123个粗略岩点几何）。高墙为静态外观，不复原未见后部训练墙、器械、真实抱石点/锚固/路线及安全设计；没有照片贴图。原场地、围网、道路、树木及旧构造均不改。视觉装饰点是粗略随机种子模拟，不得视为实物点位或可使用的攀岩路线。

接口 apply_outdoor_climbing_wall(scene,parent,data) 与 check_outdoor_climbing_wall(scene,data)。以最新真实scope几何，在 Blender4.3.2 最小场景一次检查exit0：12网格、15m主壁、2薄折檐、123装饰岩点、306区域点均成功。正式总体模型由根统一装配。
