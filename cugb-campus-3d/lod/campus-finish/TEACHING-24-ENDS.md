# 教2与教4 · 东短面增补

这次只补原楼栋东侧近景，不动既有南院门、学院牌、教4小门和楼体底图。几何都由 Python 生成，Blender 中窗玻璃、分格、砖、石、落水管和铺地可编辑。照片未直接贴图，也不随代码分发。

| 档案/底图 | 实景参考 | 本轮具体覆盖 |
| --- | --- | --- |
| B009 教2，w171762556 | [学校校园全景](https://www.cugb.edu.cn/pano/qjxy/b/) 016，场景 6664902 左面。只有照片接缝右侧朝东的墙属于本轮。 | 深灰错缝石基，暖砖角部，通长浅色腰线，七组可辨的底窗，上层浅色窗带和圆角窗裙，转角落水管与窄巷铺地。窗格尺寸、楼高和铺地缝按可见量感估设。 |
| B029 教4，w381398540 | 同一导览 040，场景 6664878 后面/右面。分别看东面近角和街道转角；枝叶遮蔽远端。 | 红砖转角、灰石基、檐、腰线、近角两列可见上层窗及一处短铺地。只表达清晰可读的近端特征；被树遮挡的窗、门和任何新牌不捏造。 |

验证：读回保存的集成文件后，检查每个网格依附原档案对象、无外部几何、模型可编辑，并发射探测射线确认窗玻璃确实在墙之外可见；同时针对照片中空白或遮挡处，检查没有额外开口。原有入口和字体走原有回归测试。

```sh
blender -b ORIGINAL.blend --python-exit-code 7 -P lod/campus-finish/refine_teaching24_ends.py -- \
  --project . --out UPDATED.blend --views teaching2-east teaching4-east
blender -b UPDATED.blend --python-exit-code 9 -P lod/campus-finish/check_teaching24_ends.py -- \
  --layers lod/conference-east/scope-layers.json.gz
```
