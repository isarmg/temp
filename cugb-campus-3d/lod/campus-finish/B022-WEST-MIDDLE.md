# 教工餐厅 B022 西侧中央长墙

校方全景 [098/6664820 r](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820817/imgs/mobile_r.jpg) 近照从新生代广场方向斜看西面，[独立099/6664819 f](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820818/imgs/mobile_f.jpg) 更正对草坪与中央长墙。原生照片中前一段平檐和转角百叶后，可辨中央坡屋面下的深色成组大窗、成对浅石柱、暖红低裙、连续灰檐。两图树冠、树干及设备遮住部分窗列，保守只补四个可辨组，不主张真实整墙统计；北端不补。低层设备、屋顶机组、临时物与门均不复刻。

正式 scope-layers.json.gz 中 B022 完整保留（scope_cut_fraction=1.0），西墙原端点(14.223,245.732)→(12.410,278.811)。此前 B022-SOUTHWEST-RETURN.md 已完成由南起8.05m西南短折面，原 refine_canteens 的 staff_south 只在 d8.05–25.1m中段建暖砖基体；东侧 staff_east 是另一方向。本批仅在 d8.22–24.87m 已可辨长墙面增构，窗、柱距和剖面尺寸为按照片比例与底板模型拟合，非实地测绘。七组原生闭合可编辑网格，原屋面、暖砖承体、南出口、东入口、西南短折与远北部分保持，场景独立集合，不进入或修改旧父节点。

集成：refine_b022_west_middle.apply(scene) 在既有B022餐厅主体/西南折面构建后；check(scene) 用于统一读回。
