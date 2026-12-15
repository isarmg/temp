# 数据来源与标记

| 项目 | 来源 | 在模型中如何使用 |
| --- | --- | --- |
| 校区身份与主要楼宇 | [中国地质大学（北京）校园风光](https://www.cugb.edu.cn/xyfg2/)、[全景校园](https://www.cugb.edu.cn/qjxy.jhtml) | 供核对名称与校区，不包含或复制校方照片、全景图与校徽 |
| 主校区边界 | [OpenStreetMap way 245164271](https://www.openstreetmap.org/way/245164271) | 地理围合、校内和近邻对象分类 |
| 建筑轮廓和图面要素 | [OpenStreetMap 区域提取](https://api.openstreetmap.org/api/0.6/map?bbox=116.3341%2C39.98536%2C116.34703%2C39.99199) | 以提取当天的公共地图为准；缺失数据不用臆造位置充数 |
| 建筑高度 | OSM `height`、`building:levels`；其余经验估算 | 单体标注来源，可按层级开关或修改；不视作现代实测 |
