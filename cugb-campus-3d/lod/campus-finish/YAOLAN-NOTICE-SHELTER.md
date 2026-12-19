# 摇篮路口东北角：四格宣传栏和浅雨棚

校方全景从路口跨过北侧斑马线可见，宣传栏位于综合办公楼西翼门之前、东北角铺地后，**不是校史馆墙、也不属于教学楼**。这一版补连排四格可辨的灰青背板、红底、浅金属框、带浅棚的棕色立柱和近处硬地。每格有可编辑“宣传栏”标题；不冒写当天公告小字、不画仪式布置或不清楚的标志，也不延长到树后看不全的一段。四格不代表真实全排统计。

| 独立机位 | 取证 |
| --- | --- |
| [085/6664833 r](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820804/imgs/mobile_r.jpg)，SHA-256 `80cde5d59fb528de7a95d1f0288294a88dacea395daaef31bde0c1eff6d0169a` | 整体斜视，看到同一办公楼西侧浅墙、四格红面、浅棚、转弯地面及斑马线。 |
| [056/6664862 f](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820775/imgs/mobile_f.jpg)，SHA-256 `2d8efea210cefae61bdbd1389b23061c142d092e0ba0be9049af6123804d4e89` | 近景确认灰板、上下红底、棕色短椽和半透明浅棚；边际同时可见已建办公楼西翼门。 |
| [056 同站 l](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820775/imgs/mobile_l.jpg)，SHA-256 `ea3adc17d7b0de8c1f1b380ff4d229f0539818eadfb5daf8fd90d52e8bcb12f6` | 确认栏体与现有路缘的前后关系；同站两幅不算两个机位。 |

用既有北道斑马线和办公楼西翼形成相对配准。四格转折、深度和高度为透视拟合，不是测绘；原始航图该角被树影部分遮住，未用来猜未见的第五格，未据此更改车道宽度。栏目下和临栏局部薄铺面贴合既有校园地面，不增台阶；斑马线、道路、树池、办公楼和其余范围保持原样。照片不随模型分发，色块仅表示可见红底。

独立重开核对 94 个可编辑节点（90 个实体网格、4 个已嵌入字体的标题）和 68 处探针或几何条件，包括前视框内红面、地面、板檐与柱脚。新构件不计为建筑根。
```sh
F=lod/campus-finish
blender -b previous.blend -t 4 --python-exit-code 9 -P "$F/refine_yaolan_notice_shelter.py" -- updated.blend
blender -b updated.blend -t 4 --python-exit-code 9 -P "$F/refine_yaolan_notice_shelter.py"
blender -b updated.blend -t 4 --python-exit-code 9 -P "$F/render_yaolan_notice_shelter.py" -- preview.png
```
