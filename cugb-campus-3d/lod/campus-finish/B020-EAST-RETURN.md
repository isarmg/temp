# 老阶梯教室（B020）东北角东返下部灰绿方砖

## 同位证据及范围
校方原始[074/l](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820793/imgs/mobile_l.jpg)，SHA256 `4c01c861e3792afd578abdcc80d53d52472250fd140c19b440573d1e2ec2fff5`，在先前已核北墙左侧（原生2500图约 x580–700）直接可辨东北折角向南返回的灰绿小方砖竖面、无可辨窗的近地墙段、连续灰石脚。不是对向教12楼高墙。原《LECTURE-HALL-NORTH》使用该站定位北墙，但未独立完成东返。本次只取照片真正可辨约4.45m东返北端、z0.0–3.66m，原楼体/未核东面上部及远段保持。近端小突形可能是灯或外机配件，照片无确定轮廓，不新增。

不同站的[075/l](https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820794/imgs/mobile_l.jpg)，SHA256 `3d1077d75b8fa76e51a2de5f940b04378bb12cc8abbd59795c403d2ae341f169`，核同楼体北墙材料、走向及其北院，不声称该站独立看见东返。074/l 已有相机估拟（站点约239.1,266.1m，朝向217.4°，中心1250px焦距）与原东北角(236.513,255.446)拟合；照片 x580–700 区间反投影近北折角约4–5m，取4.45m保守范围，非现场测量。

本轮独立下载三期Esri z19 x431580–431581、y198501–198502原瓦片，包含[12718](https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/wmts/1.0.0/default028mm/mapserver/tile/12718/19/198501/431581)、[41468](https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/wmts/1.0.0/default028mm/mapserver/tile/41468/19/198501/431581)、[49999](https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/wmts/1.0.0/default028mm/mapserver/tile/49999/19/198501/431581)，确认东北院植被和夹道相对位置；航影屋面投影偏移、树冠遮挡、不能用于低墙材质或全墙位置。园角木栅及铺地可见，但绝对定位误差尚大；本墙体候选暂不做整个院子或任意绿篱。另检索2025-06-12海洋文化节、2023-03-24世界水日活动图，夏日广场西北台阶与餐饮中心北门坡道仍被活动器材、人群遮住，不声称本轮补齐。

## 建模与真实验证
按实际B020现有根东北角与东短面18.493m建立局部坐标；沿近北4.45m，只新增实体厚0.114m方砖层（与旧北面0.124m接近）及浅冷灰石脚0.13m；方砖量级继承旧北墙，接近照片网格、不逐块几何、不产生散碎砖。原根7m、既有北/南/西、九对屋面凸体及隐藏旧示意模型不改。未知东墙仍为原体量，不猜窗门。

真实第九完整 `ninth-combined.blend` SHA256 `bd615e1d5b416d78525b55210d594f401d8dcae98846e3454ced876ccde567f6` 选择性加载全部B020、实地面与道路、原完整树干及原GN绿篱依赖；Blender 4.3.2首次应用及独立保存重开均通过190实际探针，包括140近北新墙/石脚可见、24远端原墙可见、3上部原墙可见、3原北墙仍可见及34原mesh/world签名，两个新增闭合 mesh 均可编辑。候选SHA256 `2bab483e0a15b8fbdd4d3f4ea1f07cc368edcc0e6f7fc2fa4eabbfce1519edd3`。接口 `apply(scene)`, `check(scene)`；无慢渲。
