# 新生代广场 · 东丘浅黄扁棱景石

本批补的是不同于上一批硅化木、独立位于草坪东侧分岔附近一块较大的扁角状暖黄色天然景石。照片可辨石形、色彩和位置；没有读到说明牌或准确岩种，因此不假设它属于金石坪14标本、毕业石或任何已命名景石。

- [校方098/6664820 f](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820817/imgs/mobile_f.jpg)，原始2500² SHA256 `b6143e0a30a5a35d1ac683abd6bebd93ed0de57917a92caae1d4f47b96b33b92`：画面远右草坡上浅黄色宽棱石，前面有浅色石板小径，表面横宽、突出棱角。
- 独立[校方099/6664819 f](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820818/imgs/mobile_f.jpg)，SHA256 `172250c6062115bdc352d8289b92ed2545d83789a3f5ffde07f2cdb197aeab88`：从更西的道路看同一浅黄棱石，位置处于红尖顶低房近前及红叶树下，明显与右侧横卧硅化木分开。
- 校方[硅化木官方原近照](https://www.cugb.edu.cn/u/cms/www/202104/14081234ce0g.jpg) SHA256 `242c2a0b92c093a4940605564da4073934fec8e91bf98b72b2041d935ba671bb` 的远处背景同时见该块浅黄色大棱石与相邻树、路径。该图只补外形与相对位置，非新增独立现状年代。
- [Esri Wayback 41468](https://wayback.maptiles.arcgis.com/arcgis/rest/services/world_imagery/wmts/1.0.0/default028mm/mapserver/tile/41468/19/198501/431577) SHA256 `d180925d3f25595ed62656b873596cf7ed9e08db3d07d175d2a188de7e2b8922`，[49999](https://wayback.maptiles.arcgis.com/arcgis/rest/services/world_imagery/wmts/1.0.0/default028mm/mapserver/tile/49999/19/198501/431577) SHA256 `7037ab77623e8774b98a07117efd2935146cb77c7160e88f8bfbafd0e9ead55e`，[12718](https://wayback.maptiles.arcgis.com/arcgis/rest/services/world_imagery/wmts/1.0.0/default028mm/mapserver/tile/12718/19/198501/431577) SHA256 `0707a50c1b172c0a644ad72f048d09da9558326ec151d63b4b57bb28a12a49fa`，三期同一区域中均见亮色约2m长地物；两旧版相对于已建曲径的东侧位置约x−13.6…−11.2、y262.8–264，冬版局部亮块整体向东约1–1.5m，可能影像配准、石顶面投影和树影差异，不作为石体搬动证据。拟配沿前次曲径所用原校园EPSG:32650零点E443707.894406/N4426706.448431，取中心x−12.32,y263.32，模型2.32×1.34×0.996m含约16mm沉入草地。原生z19投影像元约0.229m，不等同实景准确测量。

单块自然景石由26个模型顶点形成独立闭合石体，灰黄色风化侧面、淡黄棱状破面、略深基部材质及程序化噪声，无照片纹理、无碎石或其他展品。原草坪、原边界草皮、两大分叉曲径、原自然树干，以及此前三段硅化木和低托座全部保留不改。原同位射线地表 z0.024m，实体下沉0.016m，明确接地而非悬浮。与旧道路独立，非无障碍标定。

接口 `refine_xinshengdai_east_rock.apply(scene)` 在上一批硅化木后，`check(scene)` 重新运行独立闭合、147实体探针、原道路/全部硅化木/两草坪签名保护、完整合并树干与路面避让以及实际底面接地；旧曲径111.2m和旧硅化木78项原检查apply前后均通过。

实际使用上一批真实局部保存件 SHA256 `738e3ca733d5e7d8746fad8702f8f63bab2d07f8a0a53f8ee710f26bb09c5258`，其原对象选择性来自根真实第六前四组全场，非手工替代夹具。新保存件 SHA256 `5aeb21045e022738e41c75627579e3e053e7384a6e205177e5e4e86972b9aba9`。不额外渲染。

新候选 Blender 4.3.2 独立冷启动重开后，旧曲径、旧硅化木78项及新147探针全部再次通过，日志 `candidate.log`、`reopen.log`。当地中心转原生片(431577,198501)像素约(24.93,144.34)便于复核。
