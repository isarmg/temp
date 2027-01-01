# 东门南侧浅砖低房：西向可辨玻璃分格

基准 7bdf6c6b9f590109554577d84b0c8c3b4a64955e，上一期 [EAST-GATE-SOUTH-LOW-2026.md](EAST-GATE-SOUTH-LOW-2026.md) 已按现行2026-01-11影像建立4.58×6.50m的平顶低体量，本期只补有实景证据的西向玻璃分格及浅米错缝砖饰面。不恢复原已排除建筑，不增加档案编号、不改变原小房体积位置和其余校门设施；不猜其用途、室内、门禁、文字或设备，不声称任何现有面是可操作门。

## 同位证据与时相

- [校方学院路全景](https://www.cugb.edu.cn/pano/qjxy/b/) 较清楚的独立机位[033/f原生面](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820752/imgs/mobile_f.jpg) 2500²，在南门翼侧路尽头，右侧浅米色小房的连续平檐上部清楚可辨交错短砖行；近西向面可见宽青灰、窄深灰、宽青灰三个分段、灰框和上横料。原始像素约 x1020–1375 为整西面檐边，x1043–1218为清楚的玻璃组，右部被临时绿围挡和树遮住，下部被灌木、临时用品遮挡；只有清晰三组外观可复原。此处原模型没有对应框格。 
- 旧全景[061/b原生面](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820780/imgs/mobile_b.jpg) 从西北侧同一南门翼、南岛观赏石和小屋位置再次确认平檐、浅砖墙、玻璃带；[062/l原生面](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820781/imgs/mobile_l.jpg) 从外侧南弧翼间见小房淡砖外观和小片玻璃，不能确定其余面窗格和入口位置。
- 原全景索引的场景创建时间为2023-05-25，更新2023-11-02，不把上传或更新时间叫拍摄日。2026-04-18[校方地球日原图201724477t4n.jpg](https://www.cugb.edu.cn/u/cms/www/202604/201724477t4n.jpg) 也见浅色砖与青灰窗低房，但画面是在**北弧翼**方向，062/r同样是另一低房。明确不将北侧窗移植到南侧小房，也不据此证明南房2026各窗未改变。北房航片现行树冠遮挡，暂不任意定位。
- 本期实际再次下载 [Esri现行19/198506/431586](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/19/198506/431586) 和 [Wayback49999同片](https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/49999/19/198506/431586) 与周围，现行和历史像素SHA均与前一期相同，屋面落位保留。现行元数据为2026-01-11 WV02，0.5m，绝对精度8.47m。屋面仍存不等于逐窗最新已核。

来源原始字节SHA256：
- 033/f 21497587cce8013a400ecc1f1866791cf01d6bac7b45a8ea4dc0dc4e45dbe6b5
- 061/b 1b3d3e911e22833c9a837b7dcdb9cd1e638180a5f97a8cb9fdf0ce540f05dd46
- 062/l 14c6020792e1ad2e7030dfc5244e8915ee72cc9bdd85f90fd1345b48aaa05e7b
- 2026-04-18北侧报道图（排除移植） dd0f55ab7b926b752594dd96ed27274fad3d721fa6e776590308c591aa17cc64
- 现行主片 8985685d83ea346b2c3612969ef3e938681ae432a497bda3804e38c293635299；49999主片 91d78059c568629162af1331aa43c286b9e865c5efd37bac64ac2ea288ba560f

## 坐标和模型

直接使用真实旧八网格测得范围 x515.36–519.94、y−17.17..−10.67、顶 z3.06m，旧西侧玻璃位于 y−16.64..−11.89、z0.41..2.30m。本次在原开口内自北向南三个清楚估配分段 y−11.89/−13.07/−13.74/−15.01m（宽1.18/0.67/1.27m）；按照片可见宽窄比例近似，深度0.032–0.073m相对实墙面，旧玻璃原有退进约0.075m，保持原体量。三段相邻的纵料下端循既有开口延伸，未据此判断操作门或其下缘实测。南端余约1.63m仍用先前连续深玻璃外观，不补未证分格。

西檐浅米砖连续面、北檐可见返面及西侧旧实墙表面仅追加约8–9mm薄可编辑饰面，使用米制UV的Blender原生程序砖节点（拟配砖0.242×0.076m、灰缝约7mm，纯程序、无原片或碎砖实体）；屋面边界/高度保持。西向透明外观是三处独立暗青灰视觉玻璃与灰窄框，不建内部，不模仿图中临时挡板、活动布置、摄像/管线等设备。

集成：from refine_east_gate_south_hut_windows import apply_east_gate_south_hut_windows, check_east_gate_south_hut_windows；原南小房之后或最终室外场景 apply_east_gate_south_hut_windows(scene,parent)，重开 check_east_gate_south_hut_windows(exterior)。独立测试 test_east_gate_south_hut_windows.py。全部旧对象不改；关闭新增集合可恢复原低LOD房。

实际 Blender 4.3.2 读取根完成的 pm-combined.blend（SHA256 a7b1f1618c84f8bf55b43f32f1dbc4869525577f46e7e6cd77226775f74a6766），选择性追加旧实证小房、东门近地面及OSM校园地表构成53件真实轻量夹具；实际执行、另存和独立重开均exit0。9件新正体积闭合可编辑网格，27玻璃分段、12窄框、18砖饰面原生场景射线；旧8网格、9地面支撑射线、屋顶4.58×6.50m及B104净距2.81m均通过。53件原对象的网格Sha、位姿、父集、集合及修改器状态不变；真实整场及21室内由根统一重开验证。
