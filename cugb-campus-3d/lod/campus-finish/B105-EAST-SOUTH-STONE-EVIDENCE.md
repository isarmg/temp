# 教14东长墙南段既有码路灰石色材续段（待实际 QA，不晋升）
实际取原生校方独立002/f、002/l、003/f、003/b（2500²）：
- 002/f https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820721/imgs/mobile_f.jpg SHA256 9a03c27ff01b97d691415e2e8392908f3b2c0aad7a8871afba99b1384a243d95
- 002/l https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820721/imgs/mobile_l.jpg SHA256 5961453811c0ae106aed90af453c373e8acaadc456825efc944aa10ac243270e
- 003/f https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820722/imgs/mobile_f.jpg SHA256 167a09ba6ee8b91d77728ebbcf8c36afaa2dc7ee83f268c4bfb41214d1755c8c
- 003/b https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820722/imgs/mobile_b.jpg SHA256 be17732e5b9f25ddc66ca98b3f51ca61295f85de8175d2f9888afae4f86e36b7
同站002/f直见教14东门玻璃及灰下墙、门南连续大灰块石质通道；002/l转看向南，浅灰石板通过教14东墙和对面草地。独立003/b由南回看相同墙、四周灰石及草缘，003/f逆向可见近北灰地与远端橙红楼。校方001/f,l只校旧东院已核色材，原生SHA256 6106c34e6b3630cb79c1d244b18a6a53366aff1e33fa8ea84761b5ca964d2e96、aaf063e55479a8bfdaf0d5fb6e02587bf439d108c8a5d39307d48a6972184ba5。两独立主站002→003确认南段是现有主要通行面，不宣称同一站不同朝向是独立多期。
原已核B105墙(204.474,203.725)至(202.051,264.236)，原b105_east_south_lawn在y209.55–236.85修窄草带，原refine_teach14_east_apron2027只修同一道路w437731463的y237.3–254.8材质及新东院面，且原检查明确y225为历史沥青分支。实际道路宽约5m/顶0.0517，原材料节点仅已核北区。现只拟改旧路y210–236.7范围（约26.7m、133.5㎡名义），不用照片夸大真实宽度，不填对侧绿地、不开井盖、不新增实体，不动门阶、坡道、窄草缘、原旧节点、原原始材质和B020/B018/B016。
原旧模块源完全不变，新增4个命名节点以同一世界位置Y另做精确限域，复用旧北区石板分支，原旧混合完整连接为新混合的外分支；保留历史模式输出连接可原样回放和立即恢复当前模式。原历史225沥青控仍按旧函数执行不删，新模式以实际原路真实BVH and first hit 1400样点验证，仅已证续段选新石材；外区旧原和新边界42控。实际原材料完整节点/链接签名、旧真正路网格签名、全旧物体签名及旧草带、图书馆西铺、旧东院、旧B018、旧门、北牌和穿廊检查；负例应拒绝错误mask、错材质连接、道路位移。未运行，不可称通过。
