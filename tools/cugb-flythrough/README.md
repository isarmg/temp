# 北地学院路校区 · Blender 实模漫游

这是一项手动运行、只读仓库的渲染任务，不上传 Blender 到 Git 仓库，不创建/恢复正式 Release，
不使用私有素材或付费 runner。所有路径在 `tools/cugb-flythrough/`；
工作流为另立的 `.github/workflows/cugb-flythrough.yml`，不触发既有正式模型发布流。

## GitHub 执行顺序

1. 先选 **pilot**。显式填仍在线的官方 `release_tag` 和 `blend_sha256`，
   例如已做现场机位复核的 `cugb-campus-dc547e8daf4d` 与
   `87f7fcaea00ebe0186455c62e81704081765b726c150ecd7e439e7c60addd829`。
2. 首个 prepare job 无授权头下载该公开 Release 文件，依据 asset digest **再实际校验文件**，
   立刻保存为同一 run、1 天保留的短期输入 artifact。它在放行分片前打开这份原生模型、复核
   900 位姿/子帧净空，并实际渲出 7 张校验关键帧。如果 Release 在下载前已清理，则明确报错；
   下载并封存后正常清理，不影响同一 run 里的工作。
3. 渲染只从同一 run 的源 artifact 取数据。固定官方 Blender 4.3.2 原始 tar.xz 的 SHA-256，
   固定相机/封装源码字节，Ubuntu 24.04 标准 runner，Cycles CPU、4线程、1920×1080、16 spp、OIDN。
   试片为第 591–650 帧的 60 张真实连续帧，并记录进程真实峰值内存、用时、逐帧时间与实际
   Cycles 去噪阶段日志。OIDN 不可用会失败，不会用颗粒明显的 3 spp 静默降级。
4. 目检试片及最新正式模型的关键帧（尤其有新踏步的餐饮中心终点）后再选 **full** 并填
   审阅通过的标签及 SHA。1–900 按每组 60 帧，最多 5 组并发，单次 run 内绝不混底版。
   分片校验 JPEG 解码和 SHA-256。封装验证无漏帧、无多帧、无重复帧号，读回 H.264、
   1920×1080、30fps、yuv420p/BT.709、900 帧以及 30.000 秒，并实际解码整段。
5. Source、分片、验收视频 artifact 各留 1 天。失败分片可在原 run、artifact 尚有效时重跑，
   不要换模型续接图像。时限过后重新审阅仍在线的正式发布件和最后关键帧。工作流没有自动发布步骤。
   标准 runner 的试片实际用时/内存出来以后，才可据 15 个分片、并发 5 估整片。

## 本机断点恢复

Linux 下 Blender + Python 3.11+ 与 Pillow + FFmpeg/ffprobe。
默认不覆盖已经通过解码、配置一致的已完成帧。作业 SHA、原模型 SHA、Blender 构建、渲染参数
在清单中锁定，改任一项则换缓存目录。关机或执行环境断连后，同条命令可继续：

```bash
python3 render_cugb_jobs.py render --work pinned-full --blend /path/to/model.blend \
    --baseline-sha256 '<该正式校验值>' --start 1 --end 900 --samples 16 \
    --threads 4 --native-denoise --batch 12 --max-batches 1
python3 render_cugb_jobs.py status --work pinned-full
python3 render_cugb_jobs.py encode --work pinned-full --output cugb-campus-flythrough-30s.mp4
```

本机 907 版本 591–650 试片仅做连续性、断点恢复及严格封装验证。它确实读回 60 帧/2.000 秒，
不能拼入任何新版本成片；本机 Blender 构建未提供 OIDN。
