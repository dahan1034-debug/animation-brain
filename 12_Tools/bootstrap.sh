#!/usr/bin/env bash
# bootstrap.sh — (re)install the media toolchain used by this studio.
# The sandbox egress allows pypi.org / npmjs but NOT deb.debian.org, so no apt.
# ffmpeg is provided by the imageio-ffmpeg wheel (static binary, ffmpeg 9.x).
#
# usage: bash 12_Tools/bootstrap.sh
set -u
echo "== 1/3 python media stack (needs pypi.org) =="
pip3 install -q --break-system-packages --no-input \
  imageio-ffmpeg numpy pillow opencv-python-headless scenedetect yt-dlp 2>&1 | tail -3
# scenedetect pulls the full opencv-python build, which needs libGL (absent here).
# force the headless build back on top:
pip3 install -q --break-system-packages --force-reinstall --no-deps opencv-python-headless 2>&1 | tail -2

echo "== 2/3 verify =="
python3 - <<'PY'
import shutil, sys
checks = []
try:
    import imageio_ffmpeg
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    checks.append(("ffmpeg (static wheel)", ff))
except Exception as e:                                     # noqa: BLE001
    checks.append(("ffmpeg", f"MISSING ({e})"))
for mod in ("numpy", "cv2", "PIL"):
    try:
        m = __import__(mod)
        checks.append((mod, getattr(m, "__version__", "ok")))
    except Exception as e:                                 # noqa: BLE001
        checks.append((mod, f"MISSING ({e})"))
for bin_ in ("yt-dlp", "scenedetect"):
    checks.append((bin_, shutil.which(bin_) or "MISSING"))
for name, val in checks:
    print(f"  {name:<24} {val}")
bad = [c for c in checks if "MISSING" in str(c[1])]
sys.exit(1 if bad else 0)
PY

echo "== 3/3 offline components (already in repo, no install) =="
echo "  .agents/skills/{motion-director,shot-critic,asset-pipeline,animation-principles,manim,threejs,remotion}"
echo "  note: blender-mcp + sozai-search-mcp need a local Blender/uv host — they do NOT run in this sandbox (see TOOLS_REGISTRY.md)"
