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
