#!/usr/bin/env python3
"""Seal, restore and reconstruct pinned native GitHub Actions frame shards."""
import argparse
from collections import deque
import hashlib
import json
from pathlib import Path
import re
import shutil
import statistics

from PIL import Image

FOLDER_PREFIX = "cugb-native-shard-"
MAX_SHARD = 64


def load(p):
    return json.loads(p.read_text(encoding="utf-8"))


def save(p, data):
    p.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def sha(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def expected(first, last):
    return [f"frame-{i:04d}.jpg" for i in range(first, last + 1)]


def verify_frame(p, spec, digest=None):
    if digest is not None and sha(p) != digest:
        raise ValueError(f"Changed frame: {p}")
    with Image.open(p) as im:
        if im.format != "JPEG" or im.size != (spec["width"], spec["height"]):
            raise ValueError(f"Invalid frame: {p}")
        im.load()


def verify_spec(a, spec):
    if (spec["format"] != 1 or spec["blend_sha256"] != a.blend_sha
            or spec["script_sha256"] != a.camera_sha or spec["fps"] != 30
            or (spec["width"], spec["height"]) != (1920, 1080)
            or spec["samples"] != a.samples or spec["engine"] != "cycles"
            or spec["native_denoise"] is not True or spec["baseline_pinned"] is not True
            or "Blender 4.3.2" not in spec["blender_build"]):
        raise ValueError(f"Renderer, model or settings mismatch: {a.work}")


def verify_proof(proof, spec):
    q = proof["settings"]
    compared, repeat = proof["pixel_difference"], proof["repeat_off_control"]
    flat, log = proof["flat_noise"], proof["native_log"]
    if (proof["schema"] != 1 or proof["passed"] is not True
            or q["model_sha256"] != spec["blend_sha256"]
            or q["camera_sha256"] != spec["script_sha256"] or q["samples"] != spec["samples"]
            or q["threads"] != 4 or q["frame"] != 646
            or q["build_hash"] not in spec["blender_build"]
            or q["engine"] != "CYCLES" or q["device"] != "CPU" or q["denoiser"] != "OPENIMAGEDENOISE"
            or not re.search(r"^Denoising on:.*\bCPU\b",log["device_line"] or "",re.I)
            or not re.fullmatch(r"Type:\s*OpenImageDenoise",log["engine_line"] or "",re.I)
            or [(x["mode"], x["denoising"]) for x in q["renders"]]
               != [("off", False), ("on", True), ("off-repeat", False)]
            or proof["decoded_rgb_sha256"]["on"] == proof["decoded_rgb_sha256"]["off"]
            or compared["fraction_pixels_changed_gt2"] < .015 or compared["mae_rgb_8bit"] < .20
            or repeat["mae_rgb_8bit"] >= max(.10, .12 * compared["mae_rgb_8bit"])
            or flat["eligible_flat_tiles"] < 6 or flat["median_high_frequency_on_off_ratio"] > .95):
        raise ValueError("Missing, failed or mismatched native OIDN pixel attestation")


def timing(work, first, last):
    observed = {}
    warm = set()
    for log in sorted((work / "logs").glob("*.log")):
        k = int(log.name.split("-")[0])
        with log.open(encoding="utf-8", errors="replace") as f:
            for line in f:
                m = re.match(r"^Time: (\d+):(\d+\.\d+)", line)
                if not m:
                    continue
                if k == int(log.name.split("-")[0]):
                    warm.add(k)
                if first <= k <= last:
                    observed[k] = int(m[1]) * 60 + float(m[2])
                k += 1
    clean = [v for k, v in observed.items() if k not in warm]
    return dict(measured=len(observed), batch_first=sorted(warm), seconds=observed,
                cached_median=statistics.median(clean) if clean else None,
                average=statistics.mean(observed.values()) if observed else None)


def find_complete(work, spec, names):
    found = {}
    for name in names:
        for folder in ("frames", ".staging"):
            p = work / folder / name
            if p.is_file():
                try:
                    verify_frame(p, spec)
                except (OSError, ValueError):
                    continue  # For a partial timed-out render, never preserve broken frames.
                found[name] = p
                break
    return found


def seal(a):
    spec = load(a.work / "render-manifest.json")
    verify_spec(a, spec)
    proof = load(a.proof)
    verify_proof(proof, spec)
    names = expected(a.first, a.last)
    src = a.work / "frames"
    if sorted(x.name for x in src.iterdir()) != names:
        raise ValueError("The shard has missing or unexpected source frames")
    out = a.out / "frames"
    out.mkdir(parents=True)
    digests = {}
    for name in names:
        verify_frame(src / name, spec)
        shutil.copyfile(src / name, out / name)
        digests[name] = sha(out / name)
    save(a.out / "shard.json", dict(first=a.first, last=a.last, profile=spec, frame_sha256=digests))
    save(a.out / "oidn-proof.json", proof)
    save(a.out / "frame-timing.json", timing(a.work, a.first, a.last))


def recover(a):
    manifest = a.work / "render-manifest.json"
    if not manifest.is_file():
        print("No verified render manifest to preserve")
        return
    spec = load(manifest)
    verify_spec(a, spec)
    got = find_complete(a.work, spec, expected(a.first, a.last))
    if not got:
        print("No complete native frames to preserve")
        return
    out = a.out / "frames"
    out.mkdir(parents=True)
    ds = {}
    for name, src in got.items():
        shutil.copyfile(src, out / name)
        ds[name] = sha(out / name)
    save(a.out / "checkpoint.json", dict(first=a.first, last=a.last, profile=spec, frame_sha256=ds))
    save(a.out / "frame-timing.json", timing(a.work, a.first, a.last))
    print(f"Preserved {len(ds)}/{a.last-a.first+1} native frames for the same-run retry")


def restore(a):
    q = load(a.work / "checkpoint.json")
    spec, ds = q["profile"], q["frame_sha256"]
    verify_spec(a, spec)
    src = a.work / "frames"
    names = set(expected(a.first, a.last))
    if (q["first"], q["last"]) != (a.first, a.last) or not ds or not set(ds) <= names:
        raise ValueError("Recovery cache has the wrong frame scope")
    if set(x.name for x in src.iterdir()) != set(ds):
        raise ValueError("Recovery cache has missing or extra frames")
    for name, checksum in ds.items():
        verify_frame(src / name, spec, checksum)
    out = a.out / "frames"
    out.mkdir(parents=True)
    for name in ds:
        shutil.copyfile(src / name, out / name)
    save(a.out / "render-manifest.json", spec)
    # Keep the earlier timings distinct; a partially available run is never recounted.
    if (a.work / "frame-timing.json").is_file():
        shutil.copyfile(a.work / "frame-timing.json", a.out / "restored-frame-timing.json")
    print(f"Restored {len(ds)} native frames with pinned hashes")


def diagnostics(a):
    a.out.mkdir(parents=True)
    logs = []
    if a.probe_dir:
        logs.append(a.probe_dir / "blender.log")
        for name in ("settings.json", "oidn-proof.json", "off.png", "on.png", "off-repeat.png"):
            p = a.probe_dir / name
            if p.is_file() and p.stat().st_size <= 4_000_000:
                shutil.copyfile(p, a.out / name)
    logs += sorted((a.work / "logs").glob("*.log"))[-4:]
    selects = deque(maxlen=24)
    tails = []
    pattern = re.compile(r"denois|OpenImage|peak|Error|Traceback|^Saved:|^RESULT|CUGB_", re.I)
    for p in logs:
        if not p.is_file():
            continue
        tail = deque(maxlen=9)
        with p.open(encoding="utf-8", errors="replace") as f:
            for line in f:
                item = line.rstrip()[:540]
                tail.append(item)
                if pattern.search(line):
                    selects.append(f"{p.name}: {item}")
        tails.extend([f"--- {p.name} ---", *tail])
    (a.out / "blender-evidence.log").write_text("\n".join([*selects, *tails])+"\n", encoding="utf-8")
    manifest = a.work / "render-manifest.json"
    if manifest.is_file():
        s = load(manifest)
        got = find_complete(a.work, s, expected(a.first, a.last))
        names = sorted(got)
        sample = sorted({0, len(names)//2, len(names)-1}) if names else []
        for i in sample:
            shutil.copyfile(got[names[i]], a.out / f"sample-{names[i]}")
        save(a.out / "diagnostic-timing.json", timing(a.work, a.first, a.last))
    else:
        got = {}
    save(a.out / "diagnostics.json", dict(first=a.first,last=a.last,valid_native_frames=len(got)))


def assemble(a):
    wanted = expected(a.first, a.last)
    expected_start = a.first
    common = None
    coverage = {}
    shards = sorted(a.work.glob(FOLDER_PREFIX + "*"))
    proofs = []
    if not shards:
        raise ValueError("No frame shards were delivered")
    for folder in shards:
        m = load(folder / "shard.json")
        f, l = m["first"], m["last"]
        if not (f == expected_start and f <= l <= min(a.last, f + MAX_SHARD - 1)
                and folder.name == f"{FOLDER_PREFIX}{f:04d}"):
            raise ValueError(f"Wrong or missing shard range: {folder} {f}-{l}")
        expected_start = l + 1
        spec = m["profile"]
        verify_spec(a, spec)
        if common is not None and spec != common:
            raise ValueError("Native frame manifests differ across shards")
        common = spec
        v = load(folder / "oidn-proof.json")
        verify_proof(v, spec)
        proofs.append(dict(shard=[f,l], proof_sha256=sha(folder / "oidn-proof.json")))
        frames = folder / "frames"
        names = expected(f, l)
        ds = m["frame_sha256"]
        if sorted(ds) != names or sorted(x.name for x in frames.iterdir()) != names:
            raise ValueError(f"Missing or unexpected frames: {folder}")
        for name in names:
            if name in coverage:
                raise ValueError(f"Duplicate frame: {name}")
            verify_frame(frames / name, common, ds[name])
            coverage[name] = (frames / name, ds[name])
    if sorted(coverage) != wanted:
        raise ValueError("Frame ranges do not exactly cover the requested sequence")
    out = a.out / "frames"
    out.mkdir(parents=True)
    for name in wanted:
        p, _ = coverage[name]
        shutil.copyfile(p, out / name)
    save(a.out / "render-manifest.json", common)
    save(a.out / "coverage.json", dict(first=a.first,last=a.last,frames=len(wanted),
         shards=len(shards), profile=common, oidn_proofs=proofs))
    (a.out / "FRAME-SHA256SUMS").write_text("".join(f"{coverage[n][1]}  frames/{n}\n" for n in wanted))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode", choices=("seal", "recover", "restore", "diagnostics", "assemble"))
    p.add_argument("--work", required=True, type=Path)
    p.add_argument("--out", required=True, type=Path)
    p.add_argument("--first", type=int, required=True)
    p.add_argument("--last", type=int, required=True)
    p.add_argument("--blend-sha")
    p.add_argument("--camera-sha")
    p.add_argument("--samples", type=int, default=16)
    p.add_argument("--proof", type=Path)
    p.add_argument("--probe-dir", type=Path)
    a = p.parse_args()
    if not 1 <= a.first <= a.last <= 900 or (a.mode != "assemble" and a.last-a.first+1 > MAX_SHARD):
        p.error("Invalid frame numbers or shard longer than 64 frames")
    if a.mode != "diagnostics" and not (a.blend_sha and a.camera_sha):
        p.error("Supply both pinned model and camera hashes")
    if a.mode == "seal" and not a.proof:
        p.error("A shard needs a native OIDN pixel proof")
    dict(seal=seal,recover=recover,restore=restore,diagnostics=diagnostics,assemble=assemble)[a.mode](a)


if __name__ == "__main__":
    main()
