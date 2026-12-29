# 家属区29号楼（高三楼）东山墙
 
正式 B038/w658096480 位于学17西侧，已完成南长墙。本次不重复南墙或学17草带、北院。保留原四点轮廓、27.8m估顶高、底面和旧南立面。东短边从(32.889,307.386)到(33.689,321.976)，14.61m。
 
校方全景机位091的[正面](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820810/imgs/mobile_f.jpg)近学17北门，右侧直接看见B038东端南侧宽双窗轴和灰白横层带；[右面](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820810/imgs/mobile_r.jpg)补齐同一东端的北侧窄窗轴并可清楚读到29号牌，和既有校方平面图建筑名与南墙工程一致；[仰角](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820810/imgs/mobile_u.jpg)证上部层带及二窗轴延续到顶。实际校方全景原始图读取2500×2500，图不入仓。
 
SHA-256：091/f 995995d41ac0b6d23d74d19937098fac2fd0194f3b623a7023cd9528671e1b39；091/r 03a6bd42a89fce93a3694bbf544802b16e7094912e427da1484ac8b6a6c76b8a；091/u 814b80b485ee166ac87111efa5363b4eadf83d1d5cdeb6505eb20f0dbaefb264。
 
实际新增14.6m×24.9m东山墙2.9m以上可编辑暖赭墙、逐层浅灰层带、8排两窗轴（北窄南宽）、玻璃双扇与框、少量可见类分体外机和可读29号牌。各窗宽、层高、外机位置均视觉估配，未拍清首层不填门，北/西墙不复制，不代表实测。旧示意东窗通过可恢复Mask局部隐藏，旧网格不删，南立面及其他旧窗保持。
 
集成：在 apply_b038_south(scene,parent,data) 之后调用 apply_b038_east(scene,parent,data)；正式 readback 用 check_b038_east(scene,layers)。独立Blender4.3.2（真实南面依赖源码、B038足迹、模拟旧窗根）实建10组可编辑网格+1字牌，19表面射线通过；整校未重开，根统一实装验证完整旧窗。
