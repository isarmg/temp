#!/usr/bin/env python3
"""Seal and reconstruct one native GitHub Actions frame sequence."""
import argparse
import hashlib
import json
import re
import statistics
from pathlib import Path
import shutil

from PIL import Image

FOLDER_PREFIX = "cugb-native-shard-"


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


def seal(a):
    spec = load(a.work / "render-manifest.json")
    src = a.work / "frames"
    names = expected(a.first, a.last)
    if sorted(x.name for x in src.iterdir()) != names:
        raise ValueError("A shard contains missing or unexpected frames")
    a.out.mkdir(parents=True)
    out = a.out / "frames"
    out.mkdir()
    digests = {}
    for name in names:
        verify_frame(src / name, spec)
        shutil.copyfile(src / name, out / name)
        digests[name] = sha(out / name)
    save(a.out / "shard.json", dict(first=a.first, last=a.last, profile=spec, frame_sha256=digests))
    observed={}
    warm=set()
    for p in sorted((a.work / "logs").glob("*.log")):
        first=int(p.name.split("-")[0])
        log=p.read_text(errors="replace")
        times=[int(m)*60.+float(s) for m,s in re.findall(r"^Time: (\d+):(\d+\.\d+)",log,re.M)]
        if times:
            warm.add(first)
        for i,t in enumerate(times,first):
            if a.first<=i<=a.last:
                observed[i]=t
    if observed:
        clean=[v for k,v in observed.items() if k not in warm]
        save(a.out / "frame-timing.json", dict(measured=len(observed),batch_first=sorted(warm),
             seconds=observed,cached_median=(statistics.median(clean) if clean else None),
             average=statistics.mean(observed.values())))


def assemble(a):
    wanted = expected(a.first, a.last)
    expected_start = a.first
    shards = sorted(a.work.glob(FOLDER_PREFIX + "*"))
    common = None
    coverage = {}
    if not shards:
        raise ValueError("No frame shards were delivered")
    for folder in shards:
        m = load(folder / "shard.json")
        f, l = m["first"], m["last"]
        if not (f == expected_start and l == min(a.last, f + 59)
                and folder.name == f"{FOLDER_PREFIX}{f:04d}"):
            raise ValueError(f"Wrong or missing shard range: {folder} {f}-{l}")
        expected_start = l + 1
        spec = m["profile"]
        if common is None:
            common = spec
        if (common != spec or spec["blend_sha256"] != a.blend_sha
                or spec["script_sha256"] != a.camera_sha or spec["fps"] != 30
                or (spec["width"], spec["height"]) != (1920, 1080)
                or spec["samples"] != a.samples or spec["engine"] != "cycles"
                or not spec["native_denoise"] or not spec["baseline_pinned"]):
            raise ValueError(f"Renderer, model or settings mismatch: {folder}")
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
    a.out.mkdir(parents=True)
    out = a.out / "frames"
    out.mkdir()
    for name in wanted:
        p, _ = coverage[name]
        shutil.copyfile(p, out / name)
    save(a.out / "render-manifest.json", common)
    save(a.out / "coverage.json", dict(first=a.first, last=a.last,
         frames=len(wanted), shards=len(shards), profile=common))
    (a.out / "FRAME-SHA256SUMS").write_text("".join(f"{coverage[n][1]}  frames/{n}\n" for n in wanted))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode", choices=("seal", "assemble"))
    p.add_argument("--work", required=True, type=Path)
    p.add_argument("--out", required=True, type=Path)
    p.add_argument("--first", type=int, required=True)
    p.add_argument("--last", type=int, required=True)
    p.add_argument("--blend-sha")
    p.add_argument("--camera-sha")
    p.add_argument("--samples", type=int, default=8)
    a = p.parse_args()
    if not 1 <= a.first <= a.last <= 900:
        p.error("Frame numbers must be 1–900")
    if a.mode == "assemble" and not (a.blend_sha and a.camera_sha):
        p.error("Assembly requires the pinned .blend and camera SHA-256")
    (seal if a.mode == "seal" else assemble)(a)


if __name__ == "__main__":
    main()
