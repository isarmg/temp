# B016 图书馆东侧凹入口和玻璃雨棚

范围是蓝绿色玻璃转角以北、靠转角的首层一段。转角南侧旧入口和弧形窗罩、北端凸出的外墙、楼上窗和屋顶不改。没有依据的门扇分缝、铭牌和台阶级数不重建。

- [校方全景 011 正向](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820730/imgs/mobile_f.jpg)：同一转角旁可见细金属边框、薄玻璃罩和斜撑，后方首层灰石与内凹玻璃相邻。车遮住靠地部分。
- [校方全景 012 右向](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820731/imgs/mobile_r.jpg)：从另一机位看到玻璃转角、两根倾斜撑、长边金属框及其下方玻璃。树和石挡住北端，不能以此补足整个北翼。
- 用现有玻璃转角的北端与原东墙对齐。基础体量使用模型原始局部坐标，不改地图定位。入口局部削入约 0.66 米，棚面约高 3.04 米；宽、深、高均是相对原模型的照片估测，不是测绘值。门槛仅是接地的简单石材，不画照片不可核的具体踏级。

总装在两翼之后调用 apply_library_east_entry(scene)；可单独以正式场景为输入，另存新文件：

    blender -b cugb-campus-integrated.blend -t 2 --python-exit-code 3 -P refine_library_east_entry.py -- cugb-library-entry.blend
    blender -b cugb-library-entry.blend -t 2 --python-exit-code 3 -P check_library_east_entry.py

14 个可独立编辑的封闭部件及一个隐藏的局部切型，通过非破坏性布尔修改器形成真实凹口。旧侧面仅掩去两列首层的 8 块示意窗构件；原网格和原有东西翼遮罩保留。新验收检查玻璃确实退入、雨棚的连续薄面、两端连接、斜撑、门槛，另查外部原墙、玻璃转角与楼上窗。
