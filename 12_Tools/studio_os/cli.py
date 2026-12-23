from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .common import ROOT, ffmpeg_exe, ffprobe_exe
from .index import rebuild, search
from .media import analyze, download, import_video, probe, qa, transcribe
from .orchestrator import decide, parse_scores, plan
from .pilot import render


def parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="studio", description="RelentX / Praximorph Studio OS")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("tools", help="show installed tools and fallbacks")
    sub.add_parser("index", help="rebuild semantic index")
    query = sub.add_parser("search", help="search local knowledge")
    query.add_argument("query")
    query.add_argument("--limit", type=int, default=8)
    planning = sub.add_parser("plan", help="create orchestration and three scenario skeletons")
    planning.add_argument("idea")
    planning.add_argument("--id", required=True)
    planning.add_argument("--scores", help="clarity=5,psychological=4,visual=4,hook=5,retention=4,originality=3,consistency=4")
    planning.add_argument("--audience", default="English-speaking self-improvement audience")
    decision = sub.add_parser("decide", help="score an idea and apply editorial performance/cost gates")
    decision.add_argument("--scores", help="clarity=5,psychological=4,visual=4,hook=5,retention=4,originality=3,consistency=4")
    decision.add_argument("--retention", type=float)
    decision.add_argument("--ctr", type=float)
    decision.add_argument("--cost", type=float)
    decision.add_argument("--budget", type=float, default=100)
    import_cmd = sub.add_parser("import", help="import a local video and hash it")
    import_cmd.add_argument("path", type=Path)
    import_cmd.add_argument("--id", required=True)
    import_cmd.add_argument("--license", default="unknown")
    import_cmd.add_argument("--source", default="user-provided")
    import_cmd.add_argument("--no-copy", action="store_true")
    analysis = sub.add_parser("analyze", help="sample frames, detect scenes, OCR and make contact sheets")
    analysis.add_argument("path", type=Path)
    analysis.add_argument("--id", required=True)
    analysis.add_argument("--interval", type=float, default=0.5)
    analysis.add_argument("--no-ocr", action="store_true")
    analysis.add_argument("--ocr-every", type=float, default=2.0)
    analysis.add_argument("--max-duration", type=float)
    transcript = sub.add_parser("transcribe", help="transcribe with faster-whisper")
    transcript.add_argument("path", type=Path)
    transcript.add_argument("--id", required=True)
    transcript.add_argument("--model", default="base.en")
    transcript.add_argument("--allow-model-download", action="store_true")
    download_cmd = sub.add_parser("download", help="download a permitted public YouTube URL")
    download_cmd.add_argument("url")
    download_cmd.add_argument("--id")
    download_cmd.add_argument("--limit", type=int)
    probing = sub.add_parser("probe", help="probe video metadata")
    probing.add_argument("path", type=Path)
    quality = sub.add_parser("qa", help="verify decode, duration, dimensions, fps and audio")
    quality.add_argument("path", type=Path)
    quality.add_argument("--id", required=True)
    quality.add_argument("--duration", type=float)
    quality.add_argument("--width", type=int)
    quality.add_argument("--height", type=int)
    quality.add_argument("--fps", type=float)
    quality.add_argument("--no-audio", action="store_true")
    pilot = sub.add_parser("pilot", help="render the original 45-second pilot")
    pilot.add_argument("--output", type=Path, default=ROOT / "projects/relentx-pilot/renders/final.mp4")
    pilot.add_argument("--width", type=int, default=1920)
    pilot.add_argument("--height", type=int, default=1080)
    pilot.add_argument("--fps", type=int, default=24)
    pilot.add_argument("--no-voice", action="store_true")
    return parser


def main(argv=None):
    args = parser().parse_args(argv)
    try:
        if args.command == "tools":
            import importlib.metadata
            packages = ["yt-dlp", "imageio-ffmpeg", "opencv-python-headless", "numpy", "pandas", "Pillow", "scenedetect", "beautifulsoup4", "requests", "playwright", "pytesseract", "rapidocr-onnxruntime", "faster-whisper", "pymediainfo", "espeakng-loader", "pytest", "sozai-search-mcp"]
            result = {"python": sys.version.split()[0], "ffmpeg": ffmpeg_exe(), "ffprobe": ffprobe_exe() or "not installed; PyAV fallback", "packages": {}}
            for package in packages:
                try:
                    result["packages"][package] = importlib.metadata.version(package)
                except importlib.metadata.PackageNotFoundError:
                    result["packages"][package] = "not installed"
        elif args.command == "index":
            result = {"indexed_documents": rebuild()}
        elif args.command == "search":
            result = search(args.query, args.limit)
        elif args.command == "plan":
            result = plan(args.idea, args.id, parse_scores(args.scores), args.audience)
        elif args.command == "decide":
            result = decide(parse_scores(args.scores), args.retention, args.ctr, args.cost, args.budget)
        elif args.command == "import":
            result = import_video(args.path, args.id, args.license, args.source, not args.no_copy)
        elif args.command == "analyze":
            result = analyze(args.path, args.id, args.interval, not args.no_ocr, args.ocr_every, args.max_duration)
        elif args.command == "transcribe":
            result = transcribe(args.path, args.id, args.model, args.allow_model_download)
        elif args.command == "download":
            result = download(args.url, args.id, args.limit)
        elif args.command == "probe":
            result = probe(args.path)
        elif args.command == "qa":
            result = qa(args.path, args.id, args.duration, args.width, args.height, args.fps, not args.no_audio)
        elif args.command == "pilot":
            result = render(args.output, args.width, args.height, args.fps, not args.no_voice)
        else:
            raise ValueError("Unknown command")
        print(json.dumps(result, ensure_ascii=False, indent=2))
        if isinstance(result, dict) and (result.get("passed") is False or ("returncode" in result and result["returncode"] != 0)):
            raise SystemExit(1)
    except (ValueError, FileNotFoundError, RuntimeError) as error:
        print(f"studio: {error}", file=sys.stderr)
        raise SystemExit(1) from error
