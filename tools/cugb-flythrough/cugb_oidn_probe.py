#!/usr/bin/env python3
"""Prove native Cycles OIDN through same-sample pixel A/B, not progress text."""
import argparse
import hashlib
import json
import re
from pathlib import Path
import runpy
import statistics
import sys
import time
from types import SimpleNamespace


def digest(path):
    with Path(path).open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def save(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def render_probe(a):
    import bpy
    import _cycles

    actual = digest(bpy.data.filepath)
    if actual != a.blend_sha:
        raise ValueError(f"Pinned model mismatch: {actual}")
    s = bpy.context.scene
    mod = runpy.run_path(str(a.camera))
    mod["anchors"](s)
    poses = mod["poses"]()
    if not 1 <= a.frame <= len(poses):
        raise ValueError("Probe frame is outside the checked route")
    a.out.mkdir(parents=True)
    mod["apply_camera"](s, poses)
    mod["setup_light"](s)
    mod["settings"](
        s, SimpleNamespace(engine="cycles", native_denoise=True, samples=a.samples,
                           threads=a.threads, width=a.width, height=a.height)
    )
    c = s.cycles
    q = dict(model_sha256=actual, camera_sha256=digest(a.camera), engine=s.render.engine,
             device=c.device, devices=_cycles.available_devices("CPU"), denoiser=c.denoiser,
             denoising_prefilter=c.denoising_prefilter, denoising_input_passes=c.denoising_input_passes,
             denoising_use_gpu=getattr(c, "denoising_use_gpu", None),
             samples=c.samples, width=a.width, height=a.height, threads=s.render.threads,
             frame=a.frame, seed=c.seed, animated_seed=c.use_animated_seed,
             persistent=s.render.use_persistent_data, blender=bpy.app.version_string,
             build_hash=bpy.app.build_hash.decode(), renders=[])
    if q["engine"] != "CYCLES" or q["device"] != "CPU" or q["denoiser"] != "OPENIMAGEDENOISE":
        raise ValueError("The pinned Blender process did not select Cycles CPU / native OIDN")
    if not any("CPU" in entry for entry in q["devices"]):
        raise ValueError("The Cycles runtime did not provide a CPU device")
    print("CUGB_NATIVE_OIDN_CONFIG " + json.dumps(q), flush=True)
    save(a.out / "settings.json", q)
    s.render.image_settings.file_format = "PNG"
    s.render.image_settings.color_mode = "RGB"
    s.render.image_settings.color_depth = "8"
    for mode, on in (("off", False), ("on", True), ("off-repeat", False)):
        s.frame_set(a.frame)
        c.use_denoising = on
        if c.use_denoising != on:
            raise ValueError("Could not toggle native Cycles OIDN")
        s.render.filepath = str((a.out / f"{mode}.png").resolve())
        print(f"CUGB_OIDN_RENDER mode={mode} frame={a.frame} use_denoising={on}", flush=True)
        begin = time.perf_counter()
        bpy.ops.render.render(write_still=True)
        q["renders"].append(dict(mode=mode, denoising=on, seconds=round(time.perf_counter() - begin, 3)))
        save(a.out / "settings.json", q)


def mean_absolute(hist):
    return sum(i * v for i, v in enumerate(hist)) / sum(hist)


def rgb_delta(im1, im2):
    from PIL import ImageChops

    d = ImageChops.difference(im1, im2)
    r, g, b = d.split()
    maxdiff = ImageChops.lighter(ImageChops.lighter(r, g), b)
    h = maxdiff.histogram()
    return {"mae_rgb_8bit": statistics.mean(mean_absolute(x.histogram()) for x in (r, g, b)),
            "fraction_pixels_changed_gt2": sum(h[3:]) / sum(h),
            "fraction_pixels_changed": 1.0 - h[0] / sum(h)}


def flat_noise(im1, im2):
    from PIL import ImageChops, ImageFilter, ImageStat

    raw = im1.convert("L")
    den = im2.convert("L")
    low = den.filter(ImageFilter.GaussianBlur(2))
    residual = [ImageChops.difference(im, im.filter(ImageFilter.GaussianBlur(1.2)))
                for im in (raw, den)]
    ratios = []
    for y in range(0, raw.height - 20, 20):
        for x in range(0, raw.width - 20, 20):
            box = (x, y, x + 20, y + 20)
            smooth = low.crop(box)
            if ImageStat.Stat(smooth).stddev[0] > 6.0:
                continue
            before, after = (ImageStat.Stat(im.crop(box)).mean[0] for im in residual)
            if before >= 1.15:
                ratios.append(after / before)
    return {"eligible_flat_tiles": len(ratios),
            "median_high_frequency_on_off_ratio": statistics.median(ratios) if ratios else None}


def compare(a):
    from PIL import Image

    q = json.loads((a.out / "settings.json").read_text(encoding="utf-8"))
    if q["engine"] != "CYCLES" or q["device"] != "CPU" or q["denoiser"] != "OPENIMAGEDENOISE":
        raise ValueError("This is not a native Cycles CPU OIDN probe")
    toggles = [(x["mode"], x["denoising"]) for x in q["renders"]]
    if toggles != [("off", False), ("on", True), ("off-repeat", False)]:
        raise ValueError("The probe lacks the two OFF controls and an ON render")
    raw_log=(a.native_log or a.out / "blender.log").read_text(encoding="utf-8",errors="replace")
    seg=raw_log.partition("CUGB_OIDN_RENDER mode=on ")[2].partition("CUGB_OIDN_RENDER mode=off-repeat ")[0]
    device=next((x.strip()[:360] for x in seg.splitlines()
                 if re.search(r"^Denoising on:.*\bCPU\b",x,re.I)),None)
    eng=next((x.strip()[:120] for x in seg.splitlines()
              if re.fullmatch(r"\s*Type:\s*OpenImageDenoise\s*",x,re.I)),None)
    native_log={"device_line":device,"engine_line":eng}
    ims, file_sha, pixels_sha = [], {}, {}
    for name in ("off", "on", "off-repeat"):
        path = a.out / f"{name}.png"
        with Image.open(path) as im:
            if im.format != "PNG" or im.size != (q["width"], q["height"]):
                raise ValueError(f"Nonmatching completed probe frame: {path}")
            im.load()
            ims.append(im.convert("RGB"))
        file_sha[name] = digest(path)
        pixels_sha[name] = hashlib.sha256(ims[-1].tobytes()).hexdigest()
    difference = rgb_delta(ims[0], ims[1])
    repeat = rgb_delta(ims[0], ims[2])
    residual = flat_noise(ims[0], ims[1])
    ratio = residual["median_high_frequency_on_off_ratio"]
    accepted = (bool(device and eng) and pixels_sha["off"] != pixels_sha["on"]
                and difference["fraction_pixels_changed_gt2"] >= .015
                and difference["mae_rgb_8bit"] >= .20
                and repeat["mae_rgb_8bit"] < max(.10, .12 * difference["mae_rgb_8bit"])
                and residual["eligible_flat_tiles"] >= 6 and ratio is not None and ratio <= .95)
    proof = dict(schema=1, passed=accepted, settings=q, file_sha256=file_sha, decoded_rgb_sha256=pixels_sha,
                 pixel_difference=difference, repeat_off_control=repeat, flat_noise=residual, native_log=native_log)
    save(a.out / "oidn-proof.json", proof)
    print(json.dumps(proof, ensure_ascii=False, indent=2), flush=True)
    if not accepted:
        raise SystemExit("Native OIDN visual probe failed: inspect the raw control, OIDN and JSON evidence")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode", choices=("render", "compare"))
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--camera", type=Path)
    p.add_argument("--native-log", type=Path, help="Debug output of this exact probe process")
    p.add_argument("--blend-sha")
    p.add_argument("--frame", type=int, default=646)
    p.add_argument("--width", type=int, default=640)
    p.add_argument("--height", type=int, default=360)
    p.add_argument("--samples", type=int, default=16)
    p.add_argument("--threads", type=int, default=4)
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    a = p.parse_args(argv)
    if a.mode == "render" and (not a.camera or not a.blend_sha):
        p.error("Probe rendering needs the pinned camera and model hash")
    (render_probe if a.mode == "render" else compare)(a)


if __name__ == "__main__":
    main()
