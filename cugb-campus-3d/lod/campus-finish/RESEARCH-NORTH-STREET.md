# B010 科研楼北墙｜道路实景补建

新增可编辑北立面，不是原有镜像窗轴的重复。使用百度地图成府路 **2019 年 2 月**街景，在北门西侧对准综合科研楼北面：
[正北低角](https://map.baidu.com/search/中国地质大学(北京)东北门/@12953015.91,4838069.42,19z#panoid=09002200121902081309487627N&panotype=street&heading=184.24&pitch=0&l=19&tn=B_NORMAL_MAP&sc=0&newmap=1&shareurl=1&pid=09002200121902081309487627N)、
[上部](https://map.baidu.com/search/中国地质大学(北京)东北门/@12953015.91,4838069.42,19z#panoid=09002200121902081309487627N&panotype=street&heading=198.18&pitch=54.1&l=19&tn=B_NORMAL_MAP&sc=0&newmap=1&shareurl=1&pid=09002200121902081309487627N)、
[东北转角](https://map.baidu.com/search/中国地质大学(北京)东北门/@12952880.41,4838045.92,19z#panoid=09002200121902081306135857N&panotype=street&heading=211.22&pitch=-0.8&l=19&tn=B_NORMAL_MAP&sc=0&newmap=1&shareurl=1&pid=09002200121902081306135857N)。

三角观测可见北面两个蓝绿玻璃塔带、分离的窗阵、深色塔翼腰线、两端深石高窗、中央带石额板柱廊。底图位置用北门与东边红砖教学楼锁定。2025 年 Wayback 两期影像及既有屋面退台模块（RESEARCH-UPPER-VIEW-AUDIT.md / refine_research_roof.py）留原且与建筑三段布局一致；不宣称2019年外观即2026年现测，暂时没有证据证明北立面之后改变。照片树枝/道路遮挡处不增具体门牌、设备、室内、临时店铺或道路围栏。窗轴和高度按既有建筑尺度和照片视觉拟合，并非现场测量；保留全部屋面、原东南侧窗和草地。北墙是在原完整墙体外加可编辑立体遮罩/石板与玻璃层，没有穿墙开洞或内部结构。未复制街景图片。
集成调用 apply_research_north_street(scene,parent,layers)，在已有科研楼/屋面后。旧北面示意部件以独立遮罩恢复，原面数据和南、东、西面不删改。恢复旧显示时同时关闭新增集合并关闭旧北面 MASK。
