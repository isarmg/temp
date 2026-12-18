# 地大体育馆 B005 · 东北二层入口

## 实景和原模型
- [北地学院路校区全景](https://www.cugb.edu.cn/pano/qjxy/b/) 115（6664803）的 f、r 是同一摄影站的相邻原生立方体面。用同一透视相机拼接两面，银灰山墙近端、两列方通风口及门厅在同一画面；阶梯从东部停车侧起、沿北山墙向西上行。内侧紧邻山墙，靠车场的一侧是通长实心斜石栏；梯内有一列细银扶手。二层入口上部有较深的阴影，玻璃门面在银色外框后而非和其齐平。
- 同一入口在另一摄影站 113（6664805）的 f、r 中再次可辨；蓝旗与灯杆遮住局部台阶，但可核银色横梁、外侧斜石栏、山墙与阶梯的贴靠方向。没有把同一站的 f、r 计为两次观测。[校方入口指引](https://www.cugb.edu.cn/tzgg/48444.jhtml) 确认这是体育馆东北角通二层北厅的楼梯，不提供测绘尺寸。
- 原发布版 cugb-campus-dc547e8daf4d 有直梯和中扶手，但梯跑从北向南直对墙、两边均加石栏，并在同一墙面前放满高约 4.5 米玻璃。不改变体育馆轮廓、东侧斜玻璃、方通风口、银卷檐、其他出入口及周边路。11 个旧梯/入口件保留可逆隐藏，不删除。
- 新模保留原二层高 3.38 m；21 级、0.275 m 踏深、约 4.07 m 可走宽度、约 1.89 m 进深都是在现有校园尺度下的拟合，不宣称来自竣工图或实测。相片车位遮住踏步下部，不能据此声称精确级数。银色框与外侧石栏分开，暗门斗仍可透视辨识；不擅自建设照片中不可证实的附属楼层。

| 观察 2500 px 立方体源 | SHA256 |
| --- | --- |
| 115/f | `d9c90844aeb568e166fa190cc5dab3675f83c40004c130ac190a978f55d51c45` |
| 115/r | `abbe7373b0f88a13eb704a5399c7537de2bd631b068dc993e6e7550a423bcabf` |
| 113/f | `759962112b2658fff62b5d2d8dc1e4c2f6a292a4d615d474473962f39f1b1869` |
| 113/r | `da2d2d77f4af4f9bcaf4e8ef51b63f53cee329b69c9bd43dd242e1ca5183a12d` |

## 重放与验收
校对底版 `dc547e8daf4d` 的 `.blend` SHA256 是
`87f7fcaea00ebe0186455c62e81704081765b726c150ecd7e439e7c60addd829`。

由 `refine_gym_northeast_stair.apply_gym_northeast_stair(scene)` 构筑；由
`check_gym_northeast_stair.check_gym_northeast_stair(scene)` 校对实体、阶梯与山墙贴靠、双通行带、
外侧斜石栏、二层平台、暗门斗、后退门扇和邻接路缘/沥青的无交叉。

```sh
blender -b baseline.blend -t 3 --python-exit-code 7 -P check_gym_northeast_stair.py -- \
  apply --state compare.json --out candidate.blend
blender -b candidate.blend -t 3 --python-exit-code 7 -P check_gym_northeast_stair.py -- \
  reopen --state compare.json
```

旧件全局不可见时，Blender 冷启动不会求其世界矩阵。指纹对照只在验收进程内临时启用那 11 个旧件求值，逐一核网格、材质、属组及世界矩阵，随后恢复隐藏再验可见几何；不会把临时状态保存回文件。其他对象维持原状态对照。
