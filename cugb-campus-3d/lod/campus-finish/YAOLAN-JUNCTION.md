# 摇篮路 · 中北路口东西接驳

仅修改东西向的局部铺装、路缘和接坡。既有 7.18 m 摇篮路东段从 X=154.5 m 起的网格不变；教学楼、行道树、校史馆北侧道路不动。本补丁不等于更新整条摇篮路或四向斑马线。

| 区域（工程局部坐标） | 实景观测 | 模型值 |
| --- | --- | --- |
| 西向 X=110.75–117.6 m | 085/f 见双侧低栏，栏间约 6.9 m、两侧缘石之间约 7.4–7.8 m | 铺装 7.60 m，向旧西段及路口外扩连续过渡 |
| 东向 X=146.5–148.5 m | 085/b 的短柱后开口约 8–9 m，向东较远处收窄 | 口部约 8.40 m，向东逐段接回 7.18 m |
| 路口扇形铺装 | 4 个方向各有外缘斑马线，左右开口不对称 | 平面放坡和调过门槛，实测的是局部铺装口径，未分别量净机动车道宽；旧斑马线留待位置专项替换 |

### 独立标尺

- [校方 085 全景](https://www.cugb.edu.cn/pano/qjxy/b/) 场景 6664833：f 朝西、b 朝东；同一机位的立方面，不算两次独立采样。西向可见南北护栏与石立面，东向可见转角的短柱、路缘与开敞树带。
- [Esri Wayback](https://livingatlas.arcgis.com/wayback/) z19 / row198503 / col431579 两个不同归档版本实际读取原瓦片（约 0.229 m/像素）。34007 的西口 X≈124 m，沿 Y 轴的连续白纹峰约为 120.5、121.7、122.8、123.7、124.9、126.0、127.1、128.2 m，按多列约 1.09 m 节距；41468 东口 X≈140 m 的连续峰约 120.7、121.7、123.1、124.0、125.0、126.1、127.2、128.4 m，约 1.10 m。跨版本有位置偏差，不直接拿绝对坐标放样。34007 和 41468 瓦片 SHA-256 分别 `76093b87dea261b95f02476303ddecbd8d73e3bf8dc12acca4f1127b24cf06ef`、`92d86bc62005e0b889b77d44271b4971602ec15ad6ad61f65949364aa12b1108`。当前 [World Imagery](https://services.arcgisonline.com/arcgis/rest/services/World_Imagery/MapServer) 补见同列 row198504，确认四侧各有过街白线而非中心一组。
- 用原始影像中同向的白条中心拟合灭点后整平钉到地面，再各自用上述对应条节距转为米。085/f 路边在相机横向约 −4.2 至 −4.4 m、+3.2 至 +3.6 m；085/b 受遮荫、坡度和投影误差影响更大，故记录约 8–9 m 区间而非测绘。 [北京道路空间标准](https://ghzrzyw.beijing.gov.cn/biaozhunguanli/bz/szjgdjt/202406/t20240603_3703097.html) 只作合理性尺度比较。不把反光标线间距和铺装边线当作通行规则。

### Blender 复核

```sh
blender -b cugb-campus-integrated.blend -t 4 --python-exit-code 1 \
  -P refine_yaolan_junction.py -- /tmp/cugb-yaolan-junction.blend
blender -b /tmp/cugb-yaolan-junction.blend -t 4 --python-exit-code 1 \
  -P refine_yaolan_junction.py -- verify
```

构建时在 `apply_yaolan_east_road` 之后调用 `apply_yaolan_junction(bpy.context.scene)`，独立生成对象；若新沥青路面被意外老构件拦截，验收失败并还原原有构件。已在 `6cfcdf4` 真正发布文件上校验 1694 个路面点，确认三个实际几何尺寸并重复应用（幂等）。