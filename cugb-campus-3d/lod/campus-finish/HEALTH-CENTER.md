# B031 · 中国地质大学（北京）社区卫生服务中心

补入实际校医院的一栋，不挪动学17、不添加同名的第二主楼。用 Blender 原生可编辑几何还原外观，不使用照片贴图，也不建医疗室内。

| 实景依据 | 结论 |
| --- | --- |
| [校医院简介](https://bm.cugb.edu.cn/xyynew/yygk/yyjj/)与[校方部门位置表](https://www.cugb.edu.cn/fzdw.jhtml) | 该校医院即中国地质大学（北京）社区卫生服务中心，位于夏日广场西北。 |
| [校方学18楼介绍](https://www.cugb.edu.cn/xyfg2/39117.jhtml)及[官方校园全景](https://www.cugb.edu.cn/pano/qjxy/b/) | 校方说明学18楼紧邻校医院；102 / 6664816 b 正面看玻璃短端和南侧窄折返、红砖翼，101 / 6664817 l 为远景旁证。学17不应和学18合并或挪动。 |
| [北京市服务导图](https://map.beijing.gov.cn/place?categoryId=ekzlfwjg&placeId=695b66913161b24f3946b459) 与项目原始 OSM | 医疗服务点在 w436059505 东端近旁；学18与国际会议中心的全景方位也支持 w436059505，不采用更东侧、同名的 w436059504（B030）来放置玻璃门面。 |

保留 B031 原占地 585.49 m²；11.2 m 是底图估高，不是实测。东端玻璃采用独立窗片、金属分格和后撤的遮阳窄片；南墙先是两格玻璃折返及竖向立体青字，再接白灰立柱、浅色石带、暗红砖长翼和窗外机。檐口、分格比例、字形和牌徽为视觉近似；照片遮挡的进门细节及不清晰的英文小字不补猜，临时横幅也不做。中文按实景可读部分，用丝印青绿材质和可编辑 Noto 字体子集；来源与授权见 OFL-HealthSign.txt，复现脚本为 prepare_health_font.py。

集成接点：`apply_health_center(scene, parent, scoped, full_data)`，两套底图必须同一 UTM 原点。B031 位于当前东界以外，作为用户指定的一栋额外补入，其他建筑不随之扩展；B030 的名字及处理不在本组件修改范围。验证函数为 `check_health_center(scene, scoped, full_data)`。

```sh
blender -b BEFORE.blend --python-exit-code 9 -P lod/campus-finish/refine_health_center.py -- \
  --project . --out HEALTH.blend --preview
blender -b HEALTH.blend --python-exit-code 9 -P lod/campus-finish/check_health_center.py -- .
```

读回验证：36 个原生可编辑网格和 3 组已打包字体活字；东端玻璃 24 条射线、南折玻璃 2 条射线、南翼砖墙 3 条射线均正确命中。另外以 5 个探针验证单栋补入用接地基面不悬空；东缘贴合原底图两段路的西边（直线段名义搭接 65 mm，转接处为保持连续而伸到原路面下，不改变可见道路），与学18楼南缘仍有约 14.5 m 南北间隔，并非重划校园东界。另检验了原始四角无移动、竖向文字可解析以及三组活字朝外。

独立校验另外在东侧接缝带以 25 × 35 mm 网格检验 439,263 个点，未发现地表空洞。
