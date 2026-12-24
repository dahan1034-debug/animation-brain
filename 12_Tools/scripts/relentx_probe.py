#!/usr/bin/env python3
"""
relentx_probe.py — Forensic probe for a single video file.

Extracts, in one pass:
  * technical metadata (resolution, fps, duration, frame count, codec-free stats)
  * scene cuts (HSV-histogram correlation drop, ContentDetector-style approximation)
  * keyframes every `--sample` seconds at full resolution
  * per-keyframe color palette (k-means, k=`--palette-k`) with HEX + share%
  * per-keyframe brightness / saturation / contrast / edge-density ("detail")
  * per-second motion energy (mean abs frame delta) and cut density
  * a labelled contact sheet (grid of keyframes with timecodes)
  * report.json (machine readable) + report.md (human readable)

Usage:
  python3 relentx_probe.py VIDEO --out OUTDIR [--sample 0.5] [--scene-thr 0.35]
                                 [--palette-k 6] [--cols 6] [--max-seconds N]

Dependencies: opencv-python-headless, numpy, Pillow  (see 12_Tools/bootstrap.sh)
No ffmpeg required: decoding is done through OpenCV.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import sys
from dataclasses import dataclass, field, asdict

import cv2
import numpy as np
from PIL import Image, ImageDraw


# ----------------------------------------------------------------------------- utils
def hexn(bgr: np.ndarray) -> str:
    b, g, r = [int(round(float(x))) for x in bgr]
    return f"#{r:02X}{g:02X}{b:02X}"


def hsv_hist(frame_bgr: np.ndarray) -> np.ndarray:
    hsv = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2HSV)
    hist = cv2.calcHist([hsv], [0, 1], None, [30, 32], [0, 180, 0, 256])
    cv2.normalize(hist, hist, 0, 1, cv2.NORM_MINMAX)
    return hist


def palette(frame_bgr: np.ndarray, k: int) -> list[dict]:
    small = cv2.resize(frame_bgr, (96, 54), interpolation=cv2.INTER_AREA)
    data = small.reshape(-1, 3).astype(np.float32)
    k = max(2, min(k, len(data)))
    criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 20, 1.0)
    _, labels, centers = cv2.kmeans(
        data, k, None, criteria, 3, cv2.KMEANS_PP_CENTERS
    )
    counts = np.bincount(labels.flatten(), minlength=k).astype(float)
    shares = counts / counts.sum()
    order = np.argsort(-shares)
    out = []
    for i in order:
        c = centers[i]
        hx = hexn(c)
        out.append(
            {
                "hex": hx,
                "rgb": [int(round(v)) for v in (c[2], c[1], c[0])],
                "share": round(float(shares[i]), 4),
            }
        )
    return out


def frame_stats(frame_bgr: np.ndarray) -> dict:
    gray = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2GRAY)
    hsv = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2HSV)
    edges = cv2.Canny(gray, 80, 160)
    return {
        "brightness": round(float(gray.mean()) / 255, 4),
        "contrast_std": round(float(gray.std()) / 255, 4),
        "saturation": round(float(hsv[:, :, 1].mean()) / 255, 4),
        "detail_edges": round(float((edges > 0).mean()), 5),
    }


@dataclass
class Shot:
    index: int
    start: float
    end: float = 0.0
    keyframes: list = field(default_factory=list)

    @property
    def duration(self) -> float:
        return round(self.end - self.start, 3)


# ----------------------------------------------------------------------------- main
def probe(path: str, out: str, sample: float, scene_thr: float, k: int, cols: int, max_seconds: float | None):
    os.makedirs(os.path.join(out, "frames"), exist_ok=True)
    cap = cv2.VideoCapture(path)
    if not cap.isOpened():
        sys.exit(f"ERROR: cannot open video: {path}")

    fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    duration = (total / fps) if total else 0.0

    cut_step = max(1, int(round(fps / 10.0)))       # analyse ~10x per second for cuts
    key_step = max(1, int(round(fps * sample)))     # save a keyframe every `sample` s

    prev_hist = None
    prev_gray = None
    shots: list[Shot] = [Shot(index=1, start=0.0)]
    motion_by_sec: dict[int, list[float]] = {}
    frames_read = 0
    idx = 0

    while True:
        ok = cap.grab()
        if not ok:
            break
        if idx % key_step == 0 or idx % cut_step == 0:
            ok, frame = cap.retrieve()
            if not ok:
                break
        else:
            idx += 1
            continue

        t = idx / fps
        if max_seconds is not None and t > max_seconds:
            break

        small = cv2.resize(frame, (64, 36), interpolation=cv2.INTER_AREA)
        gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY).astype(np.float32)

        # motion energy (per sampled second)
        if prev_gray is not None:
            d = float(np.abs(gray - prev_gray).mean()) / 255.0
            motion_by_sec.setdefault(int(t), []).append(d)
        prev_gray = gray

        # scene cut detection
        if idx % cut_step == 0:
            hist = hsv_hist(small)
            if prev_hist is not None:
                corr = float(cv2.compareHist(prev_hist, hist, cv2.HISTCMP_CORREL))
                if (1.0 - corr) > scene_thr:
                    shots[-1].end = round(t, 3)
                    shots.append(Shot(index=len(shots) + 1, start=round(t, 3)))
            prev_hist = hist

        # keyframe capture
        if idx % key_step == 0:
            fname = f"f_{idx:06d}_{t:07.2f}s.jpg"
            fpath = os.path.join(out, "frames", fname)
            cv2.imwrite(fpath, frame, [int(cv2.IMWRITE_JPEG_QUALITY), 88])
            shots[-1].keyframes.append(
                {
                    "t": round(t, 3),
                    "file": fname,
                    "palette": palette(frame, k),
                    **frame_stats(frame),
                }
            )
            frames_read += 1

        idx += 1

    cap.release()
    shots[-1].end = round(max(duration, idx / fps), 3)
    shots = [s for s in shots if s.duration > 0.02]

    def sets_of(shot_key: str, fieldname: str, top: int = 4):
        vals = [kf[fieldname] for s in shots for kf in s.keyframes]
        if not vals:
            return []
        vals_sorted = sorted(vals, reverse=True)
        return [round(v, 4) for v in vals_sorted[:top]]

    motion = {sec: round(float(np.mean(v)), 4) for sec, v in sorted(motion_by_sec.items())}
    cut_times = [s.start for s in shots[1:]]
    durations = [s.duration for s in shots]
    colors_global: dict[str, float] = {}
    for s in shots:
        for kf in s.keyframes:
            for c in kf["palette"]:
                colors_global[c["hex"]] = round(colors_global.get(c["hex"], 0.0) + c["share"], 4)
    top_colors = sorted(colors_global.items(), key=lambda kv: -kv[1])[:10]

    report = {
        "source": os.path.abspath(path),
        "technical": {
            "width": w,
            "height": h,
            "aspect": round(w / h, 4) if h else None,
            "orientation": "vertical" if h > w else "horizontal" if w > h else "square",
            "fps": round(fps, 3),
            "frame_count": total,
            "duration_s": round(duration, 3),
            "keyframes_extracted": frames_read,
            "sampling_s": sample,
            "scene_threshold": scene_thr,
        },
        "editing": {
            "shot_count": len(shots),
            "cuts": cut_times,
            "cut_density_per_min": round(len(cut_times) / (duration / 60), 2) if duration else None,
            "avg_shot_len_s": round(float(np.mean(durations)), 3) if durations else None,
            "median_shot_len_s": round(float(np.median(durations)), 3) if durations else None,
            "min_shot_len_s": round(min(durations), 3) if durations else None,
            "max_shot_len_s": round(max(durations), 3) if durations else None,
        },
        "color": {"top_hex_global": [{"hex": hx, "weight": wt} for hx, wt in top_colors]},
        "light": {
            "brightest_keyframes": sets_of("", "brightness"),
            "most_contrast": sets_of("", "contrast_std"),
            "most_saturated": sets_of("", "saturation"),
            "most_detail": sets_of("", "detail_edges"),
        },
        "motion": motion,
        "shots": [asdict(s) for s in shots],
    }

    with open(os.path.join(out, "report.json"), "w", encoding="utf-8") as fh:
        json.dump(report, fh, ensure_ascii=False, indent=2)

    make_contact_sheet(out, shots, cols=cols)
    write_markdown(out, report)
    print(json.dumps({k: report[k] for k in ("technical", "editing")}, indent=2))
    print(f"shots={len(shots)} keyframes={frames_read} -> {out}")


def make_contact_sheet(out: str, shots: list[Shot], cols: int = 6, thumb_w: int = 320):
    all_kf = [(s, kf) for s in shots for kf in s.keyframes]
    if not all_kf:
        return
    first = Image.open(os.path.join(out, "frames", all_kf[0][1]["file"]))
    ratio = first.height / first.width
    thumb_h = int(thumb_w * ratio)
    label_h = 18
    rows = math.ceil(len(all_kf) / cols)
    sheet = Image.new("RGB", (cols * thumb_w, rows * (thumb_h + label_h)), (12, 12, 12))
    draw = ImageDraw.Draw(sheet)
    for i, (s, kf) in enumerate(all_kf):
        img = Image.open(os.path.join(out, "frames", kf["file"])).resize((thumb_w, thumb_h))
        x = (i % cols) * thumb_w
        y = (i // cols) * (thumb_h + label_h)
        sheet.paste(img, (x, y))
        draw.text(
            (x + 4, y + thumb_h + 3),
            f"{kf['t']:05.2f}s S{s.index} {kf['palette'][0]['hex']}",
            fill=(230, 230, 230),
        )
    sheet.save(os.path.join(out, "contact_sheet.jpg"), quality=90)


def write_markdown(out: str, report: dict):
    t, e, c = report["technical"], report["editing"], report["color"]
    lines = [
        f"# Probe report — `{os.path.basename(report['source'])}`",
        "",
        f"- **Aspect**: {t['width']}×{t['height']} ({t['orientation']}, {t['aspect']})",
        f"- **FPS**: {t['fps']} · **Duration**: {t['duration_s']}s · **Frames**: {t['frame_count']}",
        f"- **Keyframes**: {t['keyframes_extracted']} @ every {t['sampling_s']}s",
        "",
        "## Editing rhythm",
        f"- Shots: **{e['shot_count']}** · cut density **{e['cut_density_per_min']}/min**",
        f"- Shot length: avg {e['avg_shot_len_s']}s · median {e['median_shot_len_s']}s · "
        f"min {e['min_shot_len_s']}s · max {e['max_shot_len_s']}s",
        "",
        "## Dominant palette (global)",
    ]
    for item in c["top_hex_global"]:
        lines.append(f"- `{item['hex']}` — weight {item['weight']}")
    lines += ["", "## Motion energy (per second)"]
    for sec, val in report["motion"].items():
        bar = "█" * max(1, int(val * 120))
        lines.append(f"- {sec:>4}s {val:.3f} {bar}")
    with open(os.path.join(out, "report.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")


def main():
    ap = argparse.ArgumentParser(description="Forensic single-video probe (frames, cuts, palette, motion).")
    ap.add_argument("video")
    ap.add_argument("--out", required=True)
    ap.add_argument("--sample", type=float, default=0.5, help="keyframe interval in seconds")
    ap.add_argument("--scene-thr", type=float, default=0.35, help="cut sensitivity (lower = more cuts)")
    ap.add_argument("--palette-k", type=int, default=6)
    ap.add_argument("--cols", type=int, default=6)
    ap.add_argument("--max-seconds", type=float, default=None)
    a = ap.parse_args()
    probe(a.video, a.out, a.sample, a.scene_thr, a.palette_k, a.cols, a.max_seconds)


if __name__ == "__main__":
    main()
