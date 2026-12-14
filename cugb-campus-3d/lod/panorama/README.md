# 中国地质大学（北京）公开全景参考下载

仅下载学校公开浏览器本身展示的图像素材到本地建模参考目录。不登录、不访问其他账户，也不把这些媒体提交到 GitHub。输出按场景 ID 分目录，保留公开的六张方形立方体面 JPEG 原字节。体育馆也可拼合网页声明的最高分辨率瓦片，输出无损 PNG。生成清单记录尺寸、字节数与 SHA-256，六个面可检查完整性。

来源：[学院路校园全景](https://www.cugb.edu.cn/pano/qjxy/b/)（125 个场景），[体育馆全景](https://www.cugb.edu.cn/pano/tyg/)（21 个场景）。

```sh
python -m pip install Pillow
python lod/panorama/download.py campus --out sources/panorama-local/campus --list
python lod/panorama/download.py campus --out sources/panorama-local/campus --ids 6664856
python lod/panorama/download.py gym --out sources/panorama-local/gym --ids 81848569 81848581 81848582 81848579
# 下载公开目录所有场景，先确认磁盘和网络允许：
python lod/panorama/download.py campus --out sources/panorama-local/campus --all
```

体育馆 ID：篮球馆 81848569、游泳馆 81848581、羽毛球馆 81848582、三层攀岩区 81848579、一层中北大厅 81848566。用 `--native-tiles` 可按网页给定的实际规格保存完整版，不以放大后的图片当成更高原生分辨率。

这些全景用于观察建筑细部与核对可编辑 Blender 网格。一个全景的六面仍是同一机位，不能当成六个有视差的相机去训练高斯泼溅。多个机位只有在共同看到同一建筑表面且匹配成功后才用于相机定姿；缺失视角和没有比例证据的尺寸标注为估计。

## 体育馆内部模型

```sh
blender -b --factory-startup --python-exit-code 7 --python lod/panorama/build_gym.py
blender -b --factory-startup --python-exit-code 7 --python lod/panorama/build_gym_rooms.py
```

- `gym/gym-basketball.blend`：木地板、蓝红看台、伸缩座椅、篮架及白色桁架。
- `gym/gym-other-rooms.blend`：可从 Blender 的场景选择器切换游泳馆、羽毛球馆、三层攀岩区及 B1 乒乓球室。泳道、池沿、场地画线、网柱、攀岩板和保护垫都是实际可编辑几何或材质，不是把原全景贴进空房间。
- 五个室内采用各自局部坐标，尚未与室外场景按楼层、入口和测绘标高接合。公开全景支持轮廓、构件、配色及相对位置，不能据此把馆高、赛道数量、精确尺寸、座位总数或消防疏散当成测量结果。没有覆盖的房间不伪造实景复原。
- [体育馆校方资料](https://tyg.cugb.edu.cn/cggk/cgjj/)确认泳池 50 × 25 m、10 条泳道，浅深水端分别 1.2 m、2 m，羽毛球馆 10 片场地；这些规格已直接进入新版几何，外围尺寸与场地间距仍按全景估设。
