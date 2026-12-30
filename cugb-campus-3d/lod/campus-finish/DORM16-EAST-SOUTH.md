# 学16楼 B028：中北路东长墙南段与中段

## 新取证

- 百度地图公开街景 [2013年09月南端机位](https://map.baidu.com/#panoid=01002200001309201125043575F&panotype=street&heading=325&pitch=10&l=18&tn=B_NORMAL_MAP) 可见中北路西侧六层浅墙、开放阳台及首层护栏，球场在道路东侧，旁边独立住宅墙牌明确为43号，旧照不把该住宅当成学16；2013的开放阳台做法已经变化，不作为2023现状。
- 校方在线全景新增分站在公开项目元数据标为2023-10-26上传（不是实测拍摄日）：[保卫处 f](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/69064699/imgs/mobile_f.jpg) 从体育场西侧路东正看学16东面南端；[保卫处 l](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/69064699/imgs/mobile_l.jpg) 同机位南望，43号住宅牌、球场看台和南门定位与旧街景一致。
- [体育场门口 f](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/69066646/imgs/mobile_f.jpg) 有蓝底「学16」楼号牌明确锁定身份；[体育场门口 l](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/69066646/imgs/mobile_l.jpg) 沿东外墙斜看，清楚显示连续白铝封窗（含小亮窗）、红窗裙、低层外机、首层连续铁格栅、中段小窗以及凸窗侧回玻璃。[体育场内 f](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/69066375/imgs/mobile_f.jpg) 由球场内远看，再核六层排列和封窗。树枝不入模、不以车辆或临时设施作为构件。
- 因此取现状相近的2023封窗，而非从旧街景复制开放阳台。新建区域名义为南段，但包含东长墙中段；独立限定原东墙东南角朝北 0.18–44.60 模型米。北段原已核约17.6m，保持独立集合及稍窄的安全接缝。南短墙、东北端未清晰部分不改。全宽和分跨非现场实测，图上树遮部分只按两机位可见同型连续窗带作近似；中段小窗只补四个可见下层，未推测上部。出入口、住户物品、牌字细部或不确定设备不新增。不同年份图只用于确认楼宇身份及封窗变化，不能宣称2026现场验收。

## 结果与校验

独立模块 `refine_dorm16_east_south.py` 暴露 `apply(scene)`、`check(scene)`，按原B028原生顶点派生局部轴系，复用原立面材料，无新贴图、字体或外部链接库。6排共324个封窗跨（各含上下两片玻璃）、首层324根竖护栏、中段四小窗及六组侧返回边。共21个闭合可编辑网格对象、14,080顶点、10,560面。原墙体、原示意窗、既有北面/东北回墙集合均保留，不扩大模型范围。
实际验证使用GitHub正式发布 `cugb-campus-9d6da1fe7675` 的原始 .blend，核对 SHA256 `5d5defaf7118ea47a5ccde7215c30a791f24a66745e06ee288a26ba84ccb1ac5` 一致。Blender 4.3.2 选择性附入正式B028根与原东北立面集合及原示意门窗，执行模块、逐组检查流形闭合及正有向体积、局部坐标界限和数量；第二次apply不重复叠加；原根和北面网格逐顶点不变，保存重开检查及本地实景几何渲染成功。此为真实局部测试；完整校园发布和总装检查由主分支集成执行。

校方原图SHA256（原照片不入仓）：69064699/f `c596cb0481942dad28f0cab036e8526f051286afde04e4bd77dea99df1160a3d`；69064699/l `ec88c029de91d7c75a869733e369eb0dcdb958d4c8ab9f3ade2753e445ed5252`；69066646/f `ec1a0acb80e2e6afc600199d9a63cf9f3c5f6a4a6f80928d3a9a3e3f63f3cc1b`；69066646/l `7c87dcc8ba5e3deca59d3bc501c4ea6614116b97ccdff257abdd8a5a71bb2f3f`；69066375/f `402386f9b5c3839eac7c5f107a3d7ffa6cc628f2198dbcd4d618496d856746db`。
