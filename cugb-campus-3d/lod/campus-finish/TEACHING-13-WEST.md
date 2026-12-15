# 综合教学楼（教13）西立面

B011，OSM w244249221。保持 v16 底图 4 个外轮廓顶点、原北门和东阶梯门。此组件只补可辨认的西侧近景，不把其他未核面或室内列为精修。

- [学院路校方全景](https://www.cugb.edu.cn/pano/qjxy/b/) 073 / 6664845 的 r 面连同 b 面交界，从西北角分辨朝西的三道悬挑走廊、砖裙、金属挑栏、板底条灯、灰棕底座和窗。西侧门与北门不是同一门；西门上方有独立薄平雨篷，北侧沿墙坡道、正前方的石阶与同一门前平台相接。
- [校方教务通知](https://jwc.cugb.edu.cn/c/2022-03-04/748368.shtml) 和[学校周边说明](https://www.cugb.edu.cn/xxzb.jhtml)独立确认西门称谓。[校方建筑简介](https://www.cugb.edu.cn/xyfg2/39114.jhtml)复核教13身份。072 / 6664846 与 064 / 6664854 只用于对照北、东相邻方向。不可将西门再画作北门或复用东侧台阶模具。
- 全景遮挡的高位背面和南墙不修改。台阶具体尺寸、窗格重复、坡度、相对标高和门扇宽度按图估设，不能当作无障碍测绘或验收。门面不可辨认的小字不重建。原照不贴到网格、不随项目分发。

构件实为可单独编辑的 Blender 网格。使用 `apply_teaching13_west(scene, parent, layers)` 合入现有主场景；在原场景上可单独复现：

```sh
F=lod/campus-finish
blender -b v16.blend --python-exit-code 7 -P "$F/refine_teaching13_west.py" -- \
  --project "$PWD" --out "$PWD/west-test.blend" --views teaching13-west teaching13-west-access
blender -b west-test.blend --python-exit-code 7 -P "$F/check_teaching13_west.py" -- \
  lod/conference-east/scope-layers.json.gz
```

检查三层挑板、四扇玻璃的直达射线、同一平台上的五级踏面、坡道五点高度及可编辑对象归属，不新增楼号。

### 西门栏杆几何校对

独立验收发现西门阶梯两侧的旧栏杆轴线超出 4.65 m 踏面，悬在地面上方。现按原全景 073 保留两侧斜扶手，轴线内收至踏面；12 根竖杆分别落到五级踏面或上端平台，不再以扶手斜率推定柱脚标高。未改西门、坡道、外墙或原楼体轮廓，柱距及截面仍为模型尺寸。重开总装后对每根竖杆的中心和六个外缘点做向下射线，共 84 个支承点。
