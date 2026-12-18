# 北地学院路校区 · Blender 实模漫游

工作流使用标准公共 GitHub runner，只读仓库，不改正式 Release，不把 Blender 或渲染缓存推到 Git。
提交工作流代码本身不会启动渲染。可手工选 scope；专用请求文件
`tools/cugb-flythrough/requests/oidn-probe-b972.json` 若另行审批提交，只启动 b972 的单帧探针。

## 先用单帧验证，不重跑此前 80 分钟的整片试段

- **probe**（默认）：先验整条路线和两个关键帧，单张真正的 1080p/16 spp/30 fps 范围内帧
  （第 646 帧），并用同一正式模型、同一镜头、随机种子与采样做 640×360 的 OFF → ON → OFF。
  检查已解码 RGB 像素、重复 OFF 控制和平坦区相对高频噪声，同时只在实际 ON 区段要求
  `Denoising on: … CPU` 与 `Type: OpenImageDenoise`。缺官方 OIDN、无像素证据、重复控制
  不稳定或诊断失败都不会放行。单帧 MP4 只是验证封装，不是一段成片。
- **pilot**：旧片的 591–650 段，仅在确需连拍试段时选择；是真实连续 60 帧，不插帧。
- **full**：只有探针通过且已目检最新正式底版（尤其餐厅终点）后，另行明确选择。
  输入现存发布标签和该 `.blend` 的完整 SHA-256。prepare 首先冻结公开附件为同 run
  短期 artifact，重新审验 900 位姿；后续分片只读这一个固定的源件。不用 old pilot、
  不使用已被清理的发布件、不混仓库或画质参数。

## 缓存、恢复与时间预算

每组最多 60 个真实帧，一个 Blender 持久缓存批次，最多 5 组并发。渲染有 135 分钟软超时，
作业上限 165 分钟，预留取证、校验和上传时间。超时或失败时，已完成的图像逐张原生解码并
带 SHA-256 保存到独立 recovery artifact；下次同 run 重试再次核验镜头、模型、样本和每张
图像再续。无效/截断帧不保存，恢复帧不直接视作发布成片。工作流另外保留有上限的日志摘录、
A/B 原图和最多 3 张源帧，正常制品、恢复制品和诊断制品均留 1 天。硬取消或 runner 消失不能
保证上传，过期重跑需要新的锁定范围。合片必须无漏帧、无重号，逐张核 SHA 和正确的 OIDN
证明，读回真正 H.264、1920×1080、30 fps、BT.709，完整 900 张才标为 30 秒视频。

此前同版本官方 Blender 公共 runner 16 spp 试段，三个 20 帧批次实际
1,479 / 1,630 / 1,604 秒，60 帧约 78.6 分钟。整片视地段复杂度估约 4.7 万–7.2 万
CPU 墙钟秒串行，五组并行仍是数小时，不是几十分钟。4 线程、低分辨率 64 帧持久缓存试跑
证明峰值约 4.03 GiB 且维持稳定；不能用低分辨率试验外推 1080p 速度。probe 记录新版
一帧的实际内存/用时及原生证据，不宣称以一帧测出了全片吞吐。

## 本机复跑

Linux 下 Blender、Python 3.11+ 与 Pillow、FFmpeg/ffprobe。用工作流固定的官方
Blender 4.3.2 归档 SHA；不使用缺 OIDN 的 Blender 构建。先运行本机 A/B 探针：

```bash
blender -b /path/to/model.blend -t 4 --debug-cycles --python-exit-code 1 \
  --python cugb_oidn_probe.py -- render --camera render_cugb_flythrough.py \
  --blend-sha '<正式校验值>' --out probe --samples 16 --threads 4 >probe.log 2>&1
python3 cugb_oidn_probe.py compare --out probe --native-log probe.log
```

正式选择另一个 Release 后必须重新运行路线审计及最新餐厅门前代表帧。任何底版 SHA、
摄像机 SHA、采样、引擎或 Blender 构建变化均建不同缓存。907 与 dc547 试段只作证据，
不会合入 b972 或它的更新版。
