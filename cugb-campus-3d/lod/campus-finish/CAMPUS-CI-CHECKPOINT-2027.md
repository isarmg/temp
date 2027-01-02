# 正式整校验收分阶段（2027-01-02）

第86批实际完整构建耗时约162分钟，冷开在35分钟后出现西场旧签名兼容问题。为避免后续验收重试再次从零构建，将现有正式workflow拆成三个依赖阶段：build、verify、publish。

- build 使用精确触发提交、固定Blender 4.3.2原SHA，原预检和完整构建命令不变。成功后保存带SOURCE_COMMIT、SOURCE_RUN_ID、SHA256SUMS的未验证内部工作artifact，保留7天；它不能直接发布。
- verify 独立runner重取相同源码/Blender与同一run的工作件。验证提交、run及文件SHA，逐条执行原27条冷检查；验证后再次检查相同文件SHA才输出VERIFIED_COMMIT/RUN标志及已验证artifact，2天保留。
- publish 只能在verify成功后执行，校验全部源/验收标志和真实模型SHA，原GitHub Release、实际下载SHA/资产摘要和旧版本保留策略一字不改。
- 相关工作流全部29条Blender命令独立逐条对照一致，未删去任何几何验收。build/verify各330分钟、publish30分钟限时，以免单独两阶段累计超240分钟。未验证artifact保留期内同一run重新运行失败阶段可使用已经保存的构建结果。未验证件不作为用户正式下载件。

本次仅CI组织调整，不更改模型几何、材料、坐标或原验收。实际正式运行及下载结果尚待确认。
