# 教2楼东南角近景校准

依据：[中国地质大学（北京）官方校园全景](https://www.cugb.edu.cn/pano/qjxy/b/) 的 016 / 6664902 左视面。画面左下是南向短翼上的两扇银白外开窗，右侧靠角是空白红砖墩。灰石基及浅色腰带跨转角相连，东侧铺砖接地。原图只用于比对，不嵌进 Blender。

- 把南短翼原本靠角的两处模板窗形，改成一组更靠西的可辨宽窗，保留两扇独立可编辑窗扇、固定框和余光能辨的固定玻璃。外开角 64°/71° 是视觉拟合，并非现场测量。
- 仅修东南角石基、浅石腰带相碰的两端：按照两面等距交点修角，修齐原有高差；南侧加与东侧同高的窄压边。
- 东步道和路缘保留原可见顶面标高，实体底面伸进场景地面，消掉浮空；用途不是提高或拓宽路面。
- 不是换整栋楼。保留原档案号、建筑定位、南院主入口、楼牌、其他两侧的门窗、东面七组窗和其他建筑。

复现（在仓库根目录，使用上一版生成的 Blender 场景；集成构建时以 `apply_teach2_corner(scene, parent, layers)` 在 `apply_teaching24_ends` 之后执行）：

```sh
blender -b BEFORE.blend --python-exit-code 7 -P lod/campus-finish/refine_teach2_corner.py -- \
  --project . --out before.blend --before-only
blender -b BEFORE.blend --python-exit-code 7 -P lod/campus-finish/refine_teach2_corner.py -- \
  --project . --out AFTER.blend
blender -b BEFORE.blend --python-exit-code 7 -P lod/campus-finish/check_teach2_corner.py -- \
  lod/conference-east/scope-layers.json.gz --baseline
blender -b AFTER.blend --python-exit-code 7 -P lod/campus-finish/check_teach2_corner.py -- \
  lod/conference-east/scope-layers.json.gz
```

### 已重开文件验证

| 近景测点 | 原模型 | 本次 |
| --- | ---: | ---: |
| 转角石基外边对接点距离 | 310.88 mm | 0.00 mm |
| 转角浅石腰带外边对接点距离 | 494.67 mm | 0.02 mm |
| 步道脚底浮空（场景地表为 −20 mm） | 109 mm | 0 mm |
| 石路缘脚底浮空 | 117 mm | 0 mm |
| 步道 / 路缘可见顶面标高 | 149 / 237 mm | 149 / 237 mm |
| 真实可编辑外开窗扇 | 0 | 2 |
| 临转角探针 / 旁窗不动探针 | 玻璃 / 玻璃 | 砖墙 / 玻璃 |

距离是两个构件外侧接缝端点的三维距离，包括原有垂直错台，不表示实建筑存在间隙。
