from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CHANNEL = "https://youtube.com/@officialrelentx?si=zcbJdkZ8c1GPiZjh"


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def safe_id(value: str) -> str:
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,80}", value):
        raise ValueError("ID must use 1–80 ASCII letters, numbers, underscore or hyphen.")
    return value


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read_json(path: Path, default=None):
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def ffmpeg_exe() -> str:
    if os.environ.get("STUDIO_FFMPEG"):
        return os.environ["STUDIO_FFMPEG"]
    found = shutil.which("ffmpeg")
    if found:
        return found
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError as error:
        raise RuntimeError("Install imageio-ffmpeg or set STUDIO_FFMPEG.") from error


def ffprobe_exe() -> str | None:
    if os.environ.get("STUDIO_FFPROBE"):
        return os.environ["STUDIO_FFPROBE"]
    found = shutil.which("ffprobe")
    if found:
        return found
    local = ROOT / ".arena/tools/ffprobe-linux-x64"
    return str(local) if local.exists() else None


def relative(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(ROOT))
    except ValueError:
        return str(path.resolve())
