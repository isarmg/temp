# 南翼楼（教10楼 B033）北侧绿地：纠正错误建筑占位 B104

## 证据与参照

- [校党委宣传部 2024-04-02 植树报道](https://www.cugb.edu.cn/xynews/45983.jhtml)与[后勤集团 2024-05-02 记录](https://hqjt.cugb.edu.cn/c/2024-05-02/804781.shtml)明确记载南翼楼北侧绿地当时种植8棵玉兰；[2022年绿化记录](https://www.cugb.edu.cn/jdxw/42595.jhtml)也列南翼楼北侧草坪。学校2024组图九张均下载并解码检查，[完成后远景](https://www.cugb.edu.cn/u/cms/www/202404/070949496qu5.jpg) SHA256 `c5c9c87c9d79b1362fec67763a3b86868dab02167d9ef68859b577db71dee45d`、[施工与红砖背景](https://www.cugb.edu.cn/u/cms/www/202404/07094838e8oq.jpg) SHA256 `5c5dca4a3b34b091db883363d7df8dfb8ae17b35a54ba42c7ed4798cea762205`。真实照片可证草地、幼树与临街围栏关系，不据活动照复制临时绿网、人员或物件。
- 原始[OSM w1213749875 历史](https://api.openstreetmap.org/api/0.6/way/1213749875/history)（读回 SHA256 `32cadddfc18c152167ab133f0e3f6fe94201d83d10f2641ae7c0fb76a0a713b3`）2023-10-07添加建筑并一度称教11，6分钟后删除名称，仅剩 building=yes；真实教11已按校方证据定位B025，不能再把该占位当作教11或已证建筑。原GIS保持不变。
- 独立核对 [Esri Wayback 34007](https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/34007/19/198506/431585)、[41468](https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/41468/19/198506/431585)、[49999](https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/49999/19/198506/431585)、[12718](https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/12718/19/198506/431585)及[当前 World Imagery](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/19/198506/431585)。
  每版 z19 读取行198506–198507、列431585–431586，共20张256²原生瓦片。用原始 OSM 四角坐标与同一像素坐标配准：41468 见近似空场，34007、49999见开放植地及冠丛（49999可辨浅色弯径、东侧小冠树列），12718与当前四瓦片字节相同、少叶时相有地面/树影而无连续屋顶。34007、49999的季相与画面不相同，均无B104的封闭屋面；B033南邻既有L形屋面同时明晰可辨。版本发布日不是影像拍摄日；不使用影像作为模型纹理，也不声称实测边界。
  核心瓦片 SHA256 按顺序为 `a253a6b1df32654398b8f59f78840245a0c2a88df334ea4758c30c275e4fe44b`、`c1bc14ce92e474c5df8b10fbfab32ae69375a1aba663fcf6ef6b5a76fe5e43be`、`987da5e044467c3b1a059b3104017753b7a76c4f49c94ce8a023130497a92e4e`、`1a85187f530808a24d8296834cf7a3731cce55bce2c05ad0ebadf1232e49f87d`（当前同后一摘要）。
- 官方全景 [033/r](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820752/imgs/mobile_r.jpg) 可见道路东侧绿围挡遮住内部，当时不提供园内布置，不复制临时围挡。035/036/038 已用于教10西面，只证其他局部，不据其猜北墙窗格。

## 几何和验收

保留旧 B104 轮廓、原档案号与既有网格为来源追溯，关闭错误的 15.2m 高概念楼和原示意门窗的视口及渲染。原校园46个范围记录、17个校外排除及21场馆内景均保持；B104 是有证据否定的概念建筑占位，不计作当前实物楼栋。不是删掉其他真实楼栋或另建楼宇。B103已有实物低排房改建仍保持原状。

在 B104 旧范围内做一块闭合浅草土及可辨疏草土面、局部宽约2.22m可辨弯径（相对估设、未证明材料/准确宽度、北端不侵既有东门绿岛），东区按冠丛分布及学校历史记录布置8处代表性夏叶玉兰、另4处乔木代表较密绿地，以及地面独立短草簇。树高、叶密度、株间距为模型视觉拟合；不声明现在8株仍全部存活或能逐株识别；不补看不见的边界墙、未证地面或外围道路。所有枝、树叶、地面独立可编辑。本次不调整 B033 已验西门、南面、其他建筑、既有道路或植被。

由 `southwing_north_garden.apply` 在范围裁切与主场景生成后调用一次；`check` 检查真实隐藏网格、41新增网格、280草土地表与50弯径中心实际BVH探针、3524簇独立短草、12株与草面/路径净空；范围46/21/22/17依旧，本次与学17北院、教5西南翼同批总装后，8881个非目标原对象的几何、变换、显隐、材质、父级与修改器指纹一致。`render_southwing_north_garden.py` 自实际模型生成两张图。
