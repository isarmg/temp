# Sentinel‑2 真彩色 · 会议中心及以东覆盖区

- 实读场景 **S2B_50TMK_20260923_0_L2A**，2026-09-23 03:16:43 UTC，Level‑2A。源为 [Earth Search STAC 条目](https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2B_50TMK_20260923_0_L2A)。按照 [Copernicus 真彩色定义](https://documentation.dataspace.copernicus.eu/APIs/SentinelHub/UserGuides/Sentinel2BandsComposites.html)，RGB 分别用 B04、B03、B02 三个原生 10 米波段。
- 按项目 UTM 50N 米制位置原生像元窗裁取 **75×57** 像元，以中心落在东侧范围为准，保留 **3,654** 个位置。用 SCL 的 20 米分类最近邻配准检查，范围内没有被此分类标为云、云影或雪的像元；不代表完全没有薄雾或建筑阴影。未作超分辨率、拼造像元或用 RGB 推导建筑高度。
- GeoTIFF 保留裁区的原生整数像元、投影、波段缩放与偏移；PNG 为固定 0–0.30 表面反射率显示拉伸并带范围掩膜；[对齐小图](sentinel2-east-alignment.jpg)用最近邻放大作对照，细黄线是独立的 OSM 建筑轮廓，不是卫星像元提取结果。
- 真彩色供核对绿地、路轴与建筑和场地的大体关系。10 米影像看不出门窗、立面饰面或小路宽度；近景不上这个低分辨率纹理，以公开地面参照和程序化材质为主。

包含经裁区和显示处理的 Copernicus Sentinel 数据（2026）。原始数据与许可见 [Copernicus Legal Notice](https://dataspace.copernicus.eu/terms-and-conditions)。工程数据源、空间窗和 SCL 统计见同目录 scene.json。

需 GDAL Python 与 NumPy；重做显示预览另需 Pillow 和中文字体：

```bash
python lod/satellite/fetch_sentinel_east.py
python lod/satellite/preview_alignment.py
```
