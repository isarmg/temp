# 晶园北口真实双列踏板与连续草岸

原晶园草坪来自底图w648166076四角，原模型东上草边在y94.8—102.246逐渐向西终止，草与实际斜路之间形成约4—10m裸露缺口。旧竹径模块有97块踏板，北端停在(394.0,103.0)，旧报告未敢延伸到被树遮挡的斜路。第27虽读出晶园园名牌，也因旧草岸缺口和北口未定位而未添加。此次只基于可反向核对的真实北引路与两期遥感补草岸和踏板连接；不做新牌、植株、围栏或猜完整外缘。

## 实景与定位
- [020/b校方2500²原面](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820739/imgs/mobile_b.jpg) SHA256 `7c6526fe9f56bd6288010066de5853d86fdd596b22b2388d7b6621a622c9eb47` 从斜路看见双列灰石踏板由连续草岸中直接通到路边，青蓝晶园牌在照片左侧，低草、两株锥形树及后方竹林提供相对方向锚。
- [021/f不同机位](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820740/imgs/mobile_f.jpg) SHA `796b403d6364de726a62c25bff19dfbea887ac1bee24bee2aa4f168163089aa3` 从竹林口朝斜路反向看同一双列踏板与北侧横向转弯，牌在路的另一侧视向，草岸连续；远处逸夫楼与斜路为定位锚。[022/r第三机位](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820741/imgs/mobile_r.jpg) SHA `84336af6bb08131a01a5fb855d66087987a0ccdcd0ed1bb3213a8dd266d72a58` 从竹林内见北口牌背和草坪。三个机位相互独立，非同站跨面测距。
- [34007原生z19 row198504 col431583](https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/34007/19/198504/431583)（SHA `7ad1e9704b33d65d9061e079919204b32e61d3be90e82608fb1cac4d17a1c88a`）、[邻列431584](https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/34007/19/198504/431584) SHA `92093bd32e3c2b95e9bf1021a7229fd0dd88e494332d91654999872b961b116a`，原工程UTM原点443707.894406/4426706.448431精确转换：x395–400/y103–111有原踏板继续朝斜路折线，旧南段和石坪可作相对锚。
- [49999同片431583](https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/49999/19/198504/431583) SHA `f0a734da865e33f43bd97d05d673dfd61216d028be44413ea3ee22bbd0b2daad`、[431584](https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/49999/19/198504/431584) SHA `a28f5e582be035e65615f6cf7c6e71cd92cd38ec1c9e19aec73e788ad0665f10` 另时相同一北伸浅带及草岸，位置与34007有2–4m相位差，利用旧双线踏板和原路缘扣除相对差，不当作测绘。
- [41468同片431583](https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/41468/19/198504/431583) SHA `145c40baa7c0e665bb8a6af977c98322796f9ced88bdb769b7249d1fad72e9ce`、[431584](https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/41468/19/198504/431584) SHA `bae6b06d643f2a8397ccb7768c1c737464f12c3e4f860eb647dc710d8dfaf8cd` 佐证相同三角连续草岸与主路。当前服务少叶影像仍见此林园区域和斜路，但冬影遮挡细路径，不能判定所有石板的最新完整状态；发布时间不是摄片日期。原图片均只核证，不作纹理和打包资源。

## 原始实体接合
采用真实原踏板北端(394.0,103.0)、原路实际网格西缘两个独立几何锚。拟合北向折路控制点(394.28,105.35)、(395.58,107.8)、(397.15,109.0)、(399.28,109.75)、(原斜路西真实边界,110.0)；旧双列踏板宽1.12m、各块0.53m、灰石材质、顶面0.057继续沿用，两列末块边逐点沿旧斜路真实边界裁顺，不突入旧路。照片及航片不能确定全部厘米尺寸，因此名义面积长度仅为视觉拟合。46块闭合石板组成一个可编辑对象。旧草边之外只补y94.8—111、x393.4与实际旧路西缘之间、照片与航片能确定的草面，原草皮材质复用，顶面0.0235比原0.024低0.5mm避免共面，基层−0.026；原草边、竹地、树、原路和旧踏板网格均不改变。新北口草岸有明确证据才补，不再用错误旧草边逼迁园名牌，本轮园名牌仍不造。

入口 apply_jingyuan_north_entry_2027(scene,layers) 与 check_jingyuan_north_entry_2027(scene,layers)。在旧晶园竹径、斜路后执行；不更改任何旧验证代码。

## 验证保存及独立冷重开

根已核SHA第15正式发布的真实整校场景选择性追加原晶园、旧草面、斜路、林间小路、原树及原土面等144件。旧97石板、113木条、144原竹+207新竹、6732叶簇、8458旧草簇及1942新草簇、366原中心线、74原石坪、12座/15开口/18旧路缝完整先通过。新2闭合实体，连续草149.42m²、12.53m/46块双列踏板、总体正体积8.08m³；138石面+137草面+8双端真实接缝+6原车路外侧控点。144原件顶点/面环/材料/父级/矩阵/显隐/修改器签名保持，全部旧验证再次通过。冷开新Blender进程完全相同计数通过，candidate SHA256 `f642608f33dd072f36950f116db13024c3cbed665f60ab2c5f60c0f4006ce72d`。后续第26南段位于约y65—86与本区分开，整校由根统一验收。
