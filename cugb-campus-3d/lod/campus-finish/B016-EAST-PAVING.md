# B016 图书馆东侧连续石板通行带

## 照片与位置
- 校方全景 [010/b](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820729/imgs/mobile_b.jpg) SHA256 `99cd112517054b079dff77fa055b61cbae9716cf874cd35ff8790fd882aaceb7`：图书馆东南转角、门阶、侧花床前整片浅灰近方石板，纵横连续砖缝。
- 校方全景 [011/f](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820730/imgs/mobile_f.jpg) SHA256 `2fcaa90cb12255aee37f9410e388ecae312e474b80ef4d592e88c3d8d181742a`、同站 [011/l](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820730/imgs/mobile_l.jpg) SHA256 `5b364125827329bee95fdc86c0a5bd666bfebbc5b1e85e764cef5c42f6616d06`：楼与窄绿带之间，已有入门台阶、人行和小车临时活动区域；不单独绘车、活动标记与垃圾箱。
- 另站 [012/r](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820731/imgs/mobile_r.jpg) SHA256 `e3df18f0ebabe4a627e75098d82ce75dba7366d0163db94f713f433dd44cb2e3`，森园方向向图书馆，门阶前连续浅色铺面。上述全景为不同视点非独立时相。2026冬季航片支持开放通行带位置，对铺面砖缝不能测量。学校[2026-09-04后勤维修](https://hqjt.cugb.edu.cn/c/2026-09-04/856787.shtml)记载图书馆与教二周边约300平方米道路维修，但没有具体施工起止线；不据此改变原道路位置或认定本段就是整项维修范围。

## 建模范围与共存保护
在现有 B016 局部框 `refine_library_east.frame` 里，仅 y=-26..-5.25 长20.75m，内沿从墙外 d=1.63 起（已建第十一批石缘止于1.62）；门阶/对称栏杆部分绕让至2.135m，原三踏步及平台完全保留。已有道路 `w437731465` 与 `w627111140` 在原实际模型地面射线显示其真实西边界随 y 在 d约5.5–6.2浮动，并非平行线；外边逐横截实际二分搜索路缘，保持约18mm分界，以0.65m窄带平缓接到旧高程（原地面 -0.02m、石板平面 -0.005m、旧道路顶约0.052/0.053m），不抬改原路。石板图案为0.67m近正方估配材质，3.5mm半宽灰缝，非真实各砖测绘；没有分块薄片或碎砖模型。只有一个流形实体。保持原花床、道路、真实树干和其他原东侧楼面，旧石缘验收仍完整运行。

## 实际验证
使用第十一批含真实B016、原花床、道路、完整合并树干和原地表的已重开局部候选 SHA256 `109620f4a9c212638972558bc0ec7680a16e159b4572d6faf44ad910cafc0fa1`；其源为真实全校第七模型。入口 `apply(scene)`、`check(scene)`；保留整个第十一花床专项验证，新增前置地面承托、全段铺面与旧路接口专项检查。

Blender 4.3.2 实际首次应用：115个真实截面、2394个原地支撑探针、684个新增铺面/旧道路接缝探针，58原网格世界/mesh签名不变；第十一花床300探针前后均通过。候选SHA256 `943f82e89b523e8d18905a7cada6aa072a636f0a8ed36d0bccf8a61ab3a331c4`，保存并独立重新打开后，684新增、300既有花床探针及58保护签名再次通过。无另做慢渲，主代理执行完整校园集成和其他旧验收。
