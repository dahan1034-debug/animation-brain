from __future__ import annotations

import colorsys
import json
import math
import shutil
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from .common import ROOT, ffmpeg_exe, ffprobe_exe, relative, safe_id, sha256, utc_now, write_json


def probe(path: Path) -> dict:
    path = path.resolve()
    if not path.exists():
        raise FileNotFoundError(path)
    binary = ffprobe_exe()
    if binary:
        command = [binary, "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)]
        data = json.loads(subprocess.check_output(command, text=True))
        video = next((item for item in data.get("streams", []) if item.get("codec_type") == "video"), {})
        audio = next((item for item in data.get("streams", []) if item.get("codec_type") == "audio"), {})
        fps = video.get("avg_frame_rate", "0/1")
        try:
            numerator, denominator = fps.split("/")
            fps = float(numerator) / float(denominator) if float(denominator) else 0
        except (ValueError, ZeroDivisionError):
            fps = 0
        duration = float(data.get("format", {}).get("duration") or video.get("duration") or 0)
        return {"path": relative(path), "duration": duration, "width": int(video.get("width", 0)), "height": int(video.get("height", 0)), "fps": fps, "video_codec": video.get("codec_name"), "audio_codec": audio.get("codec_name"), "audio_channels": int(audio.get("channels", 0)), "sample_rate": int(audio.get("sample_rate", 0)), "orientation": orientation(int(video.get("width", 0)), int(video.get("height", 0))), "probe_backend": "ffprobe"}
    import av
    with av.open(str(path)) as container:
        video = next((stream for stream in container.streams if stream.type == "video"), None)
        audio = next((stream for stream in container.streams if stream.type == "audio"), None)
        if not video:
            raise ValueError("No video stream found.")
        fps = float(video.average_rate or video.base_rate or 0)
        duration = float(container.duration / av.time_base) if container.duration else (float(video.duration * video.time_base) if video.duration and video.time_base else 0)
        return {"path": relative(path), "duration": duration, "width": video.width, "height": video.height, "fps": fps, "video_codec": video.codec_context.name, "audio_codec": audio.codec_context.name if audio else None, "audio_channels": audio.codec_context.channels if audio else 0, "sample_rate": audio.codec_context.sample_rate if audio else 0, "orientation": orientation(video.width, video.height), "probe_backend": "PyAV"}


def orientation(width: int, height: int) -> str:
    if not width or not height:
        return "unknown"
    return "horizontal" if width > height else "vertical" if height > width else "square"


def import_video(source: Path, video_id: str, license_name: str = "unknown", source_name: str = "user-provided", copy: bool = True) -> dict:
    source = source.resolve()
    video_id = safe_id(video_id)
    if not source.exists():
        raise FileNotFoundError(source)
    target = ROOT / "02_Raw_Videos" / f"{video_id}{source.suffix.lower()}"
    if copy and source != target:
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.exists() and sha256(target) != sha256(source):
            raise FileExistsError(f"A different file already exists at {target}.")
        if not target.exists():
            shutil.copy2(source, target)
    else:
        target = source
    metadata = probe(target)
    result = {"id": video_id, "source": source_name, "license": license_name, "production_allowed": license_name.lower() in {"cc0", "public-domain", "original", "user-authorized"}, "sha256": sha256(target), "imported_at": utc_now(), "file": relative(target), "metadata": metadata}
    write_json(ROOT / "05_Micro_Analysis" / video_id / "manifest.json", result)
    return result


def scene_boundaries(path: Path, duration: float) -> list[dict]:
    candidates: list[tuple[float,str]] = []
    try:
        from scenedetect import AdaptiveDetector, ContentDetector, detect
        for name, detector in (("ContentDetector-18", ContentDetector(threshold=18, min_scene_len=8)), ("AdaptiveDetector-2.5", AdaptiveDetector(adaptive_threshold=2.5, min_scene_len=8))):
            for start, end in detect(str(path), detector, show_progress=False):
                candidates.append((float(start.seconds), f"PySceneDetect-{name}"))
    except Exception:
        pass
    cap = cv2.VideoCapture(str(path))
    previous = None
    previous_mean = 0.0
    fps = cap.get(cv2.CAP_PROP_FPS) or 24
    frame = 0
    while cap.isOpened() and frame / fps <= duration:
        ok, image = cap.read()
        if not ok:
            break
        gray = cv2.cvtColor(cv2.resize(image, (320, 180)), cv2.COLOR_BGR2GRAY)
        mean = float(gray.mean())
        if previous is not None:
            diff = float(cv2.absdiff(previous, gray).mean())
            dip = mean < 15 and previous_mean >= 15 and diff > 8
            hard_cut = diff > 15
            if dip or hard_cut:
                candidates.append((frame / fps, "OpenCV-dip-or-hard-cut-candidate"))
        previous = gray
        previous_mean = mean
        frame += 1
    cap.release()
    boundaries = [(0.0, "start")]
    for time, method in sorted(candidates):
        if 0.25 < time < duration - 0.25 and all(abs(time - existing) > 0.25 for existing, _ in boundaries):
            boundaries.append((round(time, 3), method))
    boundaries.append((round(duration, 3), "end"))
    return [{"start": start, "end": end, "method": method} for (start, _), (end, method) in zip(boundaries, boundaries[1:])]



def colors(frame) -> list[dict]:
    pixels = cv2.resize(frame, (64, 64)).reshape(-1, 3).astype(np.float32)
    criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 20, 0.2)
    _, labels, centers = cv2.kmeans(pixels, 3, None, criteria, 3, cv2.KMEANS_PP_CENTERS)
    counts = np.bincount(labels.flatten())
    results = []
    for index in np.argsort(counts)[::-1]:
        b, g, r = [int(round(value)) for value in centers[index]]
        hue, lightness, saturation = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
        results.append({"hex": f"#{r:02X}{g:02X}{b:02X}", "rgb": [r, g, b], "hsl": [round(hue * 360, 1), round(saturation * 100, 1), round(lightness * 100, 1)], "share": round(float(counts[index] / len(pixels)), 3)})
    return results


def frame_metrics(frame, previous) -> dict:
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    small = cv2.resize(gray, (320, 180))
    motion = float(cv2.absdiff(small, previous).mean()) if previous is not None else 0.0
    return {"brightness": round(float(gray.mean()), 2), "contrast_std": round(float(gray.std()), 2), "motion_mean_abs": round(motion, 2), "motion_changed_pixels": round(float(np.mean(cv2.absdiff(small, previous) > 18)), 3) if previous is not None else 0.0, "colors": colors(frame)}, small


def font(size: int, bold: bool = False):
    candidates = [ROOT / "07_Assets/Fonts/DejaVuSans-Bold.ttf" if bold else ROOT / "07_Assets/Fonts/DejaVuSans.ttf", Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")]
    for candidate in candidates:
        if candidate.exists():
            return ImageFont.truetype(str(candidate), size)
    return ImageFont.load_default()


def contact_sheet(frames: list[dict], output: Path, title: str, columns: int = 4, rows: int = 3) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    thumb_w, thumb_h = 320, 180
    margin, gap, header, footer = 24, 16, 72, 42
    sheet = Image.new("RGB", (margin * 2 + columns * thumb_w + gap * (columns - 1), header + rows * (thumb_h + footer) + gap * (rows - 1) + margin), "#0B1018")
    draw = ImageDraw.Draw(sheet)
    draw.text((margin, 18), title, font=font(25, True), fill="#F4F5F7")
    for index, item in enumerate(frames[:columns * rows]):
        x = margin + (index % columns) * (thumb_w + gap)
        y = header + (index // columns) * (thumb_h + footer + gap)
        image = Image.open(item["path"]).convert("RGB")
        image.thumbnail((thumb_w, thumb_h), Image.Resampling.LANCZOS)
        sheet.paste(image, (x + (thumb_w - image.width) // 2, y + (thumb_h - image.height) // 2))
        draw.rectangle((x, y, x + thumb_w, y + thumb_h), outline="#263345", width=1)
        draw.text((x, y + thumb_h + 8), f"{item['time']:.2f}s | {item.get('label','frame')}", font=font(15), fill="#AEB9C7")
    sheet.save(output, quality=88)


def ocr_frame(frame) -> list[dict]:
    try:
        from rapidocr_onnxruntime import RapidOCR
        engine = getattr(ocr_frame, "_engine", None)
        if engine is None:
            engine = RapidOCR(intra_op_num_threads=1, inter_op_num_threads=1)
            ocr_frame._engine = engine
        result, _ = engine(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
        return [{"text": item[1], "confidence": round(float(item[2]), 3), "box": [[int(x), int(y)] for x, y in item[0]]} for item in (result or [])]
    except Exception as error:
        return [{"error": str(error)}]


def analyze(path: Path, video_id: str, interval: float = 0.5, ocr: bool = True, ocr_every: float = 2.0, max_duration: float | None = None) -> dict:
    video_id = safe_id(video_id)
    if not 0.1 <= interval <= 1:
        raise ValueError("Interval must be 0.1–1 seconds; 0.5 is recommended.")
    metadata = probe(path)
    duration = min(metadata["duration"], max_duration) if max_duration else metadata["duration"]
    if duration <= 0:
        raise ValueError("Could not determine video duration.")
    scenes = scene_boundaries(path, duration)
    targets = {round(index * interval, 3) for index in range(int(duration / interval) + 1)}
    targets.update(round(scene["start"], 3) for scene in scenes if scene["start"] < duration)
    targets = sorted(targets)
    frames_dir = ROOT / "03_Frames_ContactSheets/frames" / video_id
    frames_dir.mkdir(parents=True, exist_ok=True)
    cap = cv2.VideoCapture(str(path))
    fps = metadata["fps"] or cap.get(cv2.CAP_PROP_FPS) or 24
    frame_number = 0
    previous = None
    sampled = []
    target_frames = {max(0, round(time * fps)): time for time in targets}
    last_ocr = -100.0
    while cap.isOpened() and frame_number <= max(target_frames):
        ok, frame = cap.read()
        if not ok:
            break
        if frame_number in target_frames:
            time = target_frames[frame_number]
            metrics, previous = frame_metrics(frame, previous)
            image = frames_dir / f"{frame_number:07d}.jpg"
            cv2.imwrite(str(image), frame, [cv2.IMWRITE_JPEG_QUALITY, 88])
            entry = {"time": time, "frame": frame_number, "path": relative(image), **metrics}
            if ocr and time - last_ocr >= ocr_every - 0.001:
                entry["ocr"] = ocr_frame(frame)
                last_ocr = time
            sampled.append(entry)
        frame_number += 1
    cap.release()
    output = ROOT / "05_Micro_Analysis" / video_id
    output.mkdir(parents=True, exist_ok=True)
    sheets = []
    for index in range(0, len(sampled), 12):
        sheet = ROOT / "03_Frames_ContactSheets" / video_id / f"sheet-{index // 12 + 1:03d}.jpg"
        contact_sheet([{**item, "path": ROOT / item["path"]} for item in sampled[index:index + 12]], sheet, f"{video_id} | sampled frames | {index // 12 + 1:03d}")
        sheets.append(relative(sheet))
    result = {"id": video_id, "source": relative(path), "analyzed_at": utc_now(), "interval": interval, "duration_analyzed": duration, "metadata": metadata, "scenes": scenes, "frames": sampled, "contact_sheets": sheets, "ocr": ocr, "ocr_every": ocr_every if ocr else None, "live_action": "requires human/vision review; automatic metrics do not identify live action", "rights": "reference_only unless explicitly authorized"}
    write_json(output / "analysis.json", result)
    return result


def transcribe(path: Path, video_id: str, model: str = "base.en", allow_download: bool = False) -> dict:
    from faster_whisper import WhisperModel
    video_id = safe_id(video_id)
    model_path = Path(model)
    if model_path.exists():
        model = str(model_path)
    try:
        whisper = WhisperModel(model, device="cpu", compute_type="int8", local_files_only=not allow_download)
    except Exception as error:
        raise RuntimeError(f"Whisper model unavailable locally: {error}. Provide --model /path/to/model or --allow-model-download in a permitted environment.") from error
    segments, info = whisper.transcribe(str(path), word_timestamps=True)
    rows = [{"start": round(segment.start, 3), "end": round(segment.end, 3), "text": segment.text.strip(), "words": [{"start": round(word.start, 3), "end": round(word.end, 3), "word": word.word} for word in (segment.words or [])]} for segment in segments]
    output = ROOT / "04_Transcripts_Audio" / f"{video_id}.json"
    write_json(output, {"id": video_id, "model": model, "language": info.language, "segments": rows})
    (output.with_suffix(".srt")).write_text(srt(rows), encoding="utf-8")
    return {"id": video_id, "segments": len(rows), "output": relative(output)}


def srt(rows: list[dict]) -> str:
    def stamp(value):
        milliseconds = round(value * 1000)
        hours, milliseconds = divmod(milliseconds, 3600000)
        minutes, milliseconds = divmod(milliseconds, 60000)
        seconds, milliseconds = divmod(milliseconds, 1000)
        return f"{hours:02d}:{minutes:02d}:{seconds:02d},{milliseconds:03d}"
    return "\n".join(f"{index}\n{stamp(row['start'])} --> {stamp(row['end'])}\n{row['text']}\n" for index, row in enumerate(rows, 1))


def qa(path: Path, video_id: str, duration: float | None = None, width: int | None = None, height: int | None = None, fps: float | None = None, require_audio: bool = True) -> dict:
    video_id = safe_id(video_id)
    metadata = probe(path)
    checks = {"video_stream": metadata["width"] > 0 and metadata["height"] > 0, "duration": duration is None or abs(metadata["duration"] - duration) <= 0.15, "width": width is None or metadata["width"] == width, "height": height is None or metadata["height"] == height, "fps": fps is None or abs(metadata["fps"] - fps) <= 0.05, "audio": not require_audio or bool(metadata["audio_codec"])}
    command = [ffmpeg_exe(), "-v", "error", "-i", str(path), "-f", "null", "-"]
    decode = subprocess.run(command, capture_output=True, text=True)
    checks["decode"] = decode.returncode == 0 and not decode.stderr.strip()
    audio_levels = {}
    if metadata["audio_codec"]:
        volume = subprocess.run([ffmpeg_exe(), "-hide_banner", "-i", str(path), "-af", "volumedetect", "-f", "null", "-"], capture_output=True, text=True)
        import re
        for key in ("mean_volume", "max_volume"):
            match = re.search(rf"{key}:\s*([-\d.]+) dB", volume.stderr)
            if match:
                audio_levels[key] = float(match.group(1))
        checks["audio_non_silent"] = audio_levels.get("max_volume", -100) > -60
        checks["audio_no_clipping"] = audio_levels.get("max_volume", 100) <= -0.1
    cap = cv2.VideoCapture(str(path))
    sampled = []
    for second in range(0, int(metadata["duration"]) + 1):
        cap.set(cv2.CAP_PROP_POS_MSEC, second * 1000)
        ok, frame = cap.read()
        if ok:
            sampled.append(float(cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY).mean()))
    cap.release()
    checks["not_black"] = bool(sampled) and sum(value > 8 for value in sampled) >= max(1, len(sampled) * 0.9)
    result = {"id": video_id, "checked_at": utc_now(), "metadata": metadata, "checks": checks, "passed": all(checks.values()), "audio_levels": audio_levels, "sampled_luma": [round(value, 2) for value in sampled], "decode_stderr": decode.stderr.strip()}
    write_json(ROOT / "10_Reviews_Critique" / f"{video_id}_qa.json", result)
    return result


def download(url: str, video_id: str | None = None, limit: int | None = None) -> dict:
    playlist = "/videos" in url or "/shorts" in url or "/playlist" in url
    command = [sys.executable, "-m", "yt_dlp", "--ignore-config", "--socket-timeout", "12", "--retries", "1", "--yes-playlist" if playlist else "--no-playlist", "--write-info-json", "--write-subs", "--sub-langs", "en.*,ar.*", "--format", "bv*[height<=1080]+ba/b[height<=1080]/b", "--output", str(ROOT / "02_Raw_Videos" / (f"{safe_id(video_id)}.%(ext)s" if video_id else "%(id)s.%(ext)s")), url]
    if limit and playlist:
        command.extend(["--playlist-end", str(limit)])
    result = subprocess.run(command, capture_output=True, text=True)
    data = {"url": url, "returncode": result.returncode, "stdout": result.stdout, "stderr": result.stderr, "at": utc_now()}
    write_json(ROOT / "01_Channel_Intelligence" / "download-attempt.json", data)
    return data
