# 中国地质大学（北京）学院路主校区 · 可编辑 3D 模型

范围为北京市海淀区学院路 29 号主校区及近邻背景，不含雄安、海南校区或任何楼内空间。[校方校园资料](https://www.cugb.edu.cn/xyfg2/)用于核对地址、校门朝向和主要楼名；平面几何来自公开地图。[校园边界](https://www.openstreetmap.org/way/245164271)用于划分主校区。不是工程测绘，也不是按照片重建的实景扫描。

## 数据底图

- 北京时间 2026-12-14 提取校园建筑轮廓、道路、场地与部分校门点。项目按 WGS84 / UTM 50N 投影，以 116.3406423°E、39.9886573°N 的投影位置为局部零点，X 东、Y 北，单位米。
- 首轮识别校内建筑对象 114 个，其中 43 个有名字。114 个建筑对象中，3 个有地图高度值，20 个由地图层数换算，91 个高度按用途与占地量级估算。地图标注值未经实地复测，层数换算值也不是测量值。
- 建筑以可读的体量表示；不能用来做施工、室内导航、消防、实测高度或最新改造方案判断。对边界附近存在重叠的开源数据、未入图的附属小建筑、园林树木和立面细节保留不确定性。

复算底图（Python 3.10+、Shapely、pyproj）：

```bash
python -m pip install shapely pyproj
mkdir -p sources
gzip -dc sources/cugb.osm.gz > sources/cugb.osm
python prepare.py
```

地图数据 © [OpenStreetMap 贡献者](https://www.openstreetmap.org/copyright)，下载数据与派生底图依 [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) 使用。原始出版链接见 `SOURCES.md`。
