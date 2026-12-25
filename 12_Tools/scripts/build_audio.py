#!/usr/bin/env python3
"""
build_audio.py — assembles the PILOT 001 soundtrack.

Outputs
  renders/audio/timeline.json   section starts / durations (drives the video render)
  renders/audio/pilot001_mix.wav  music bed + VO, loudness-normalised to -14 LUFS

Music is synthesised from scratch with numpy (no third-party samples, no licence issues):
  * drone: detuned low sines (A1/E2/A2) with slow amplitude LFO
  * sub hits on section starts
  * sparse percussion after 00:23 (matches the script's "percussion starts" cue)
  * sidechain ducking of the bed under the VO envelope

usage: python3 12_Tools/scripts/build_audio.py
"""
from __future__ import annotations

import json
import math
import os
import subprocess
import wave

import numpy as np

SR = 44100
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
VO_DIR = os.path.join(ROOT, "04_Transcripts_Audio", "vo")
OUT_DIR = os.path.join(ROOT, "09_Projects", "pilot-90-second-rule", "renders", "audio")

SECTIONS = [
    # (key, vo file, gap before, gap after)
    ("hook", "s1_hook.mp3", 0.0, 0.6),
    ("diagnose", "s2_diagnose.mp3", 0.0, 0.6),
    ("promise", "s3_promise.mp3", 0.0, 0.8),
    ("step1", "s4_step1.mp3", 0.0, 0.8),
    ("step2", "s5_step2.mp3", 0.0, 0.8),
    ("step3", "s6_step3.mp3", 0.0, 0.9),
    ("step4", "s7_step4.mp3", 0.0, 0.8),
    ("step5", "s8_step5.mp3", 0.0, 0.9),
    ("close", "s9_close.mp3", 0.0, 1.4),
]
FF = subprocess.check_output(["python3", "-c", "import imageio_ffmpeg;print(imageio_ffmpeg.get_ffmpeg_exe())"]).decode().strip()


def decode(path: str) -> np.ndarray:
    """decode any audio file -> mono float32 numpy at SR."""
    raw = subprocess.run(
        [FF, "-v", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
        capture_output=True, check=True,
    ).stdout
    return np.frombuffer(raw, dtype=np.float32).astype(np.float64)


def wav_write(path: str, data: np.ndarray):
    data = np.clip(data, -1.0, 1.0)
    pcm = (data * 32767).astype("<i2")
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


def env_follower(x: np.ndarray, attack=0.02, release=0.35) -> np.ndarray:
    """simple one-pole envelope follower."""
    a = math.exp(-1.0 / (attack * SR))
    r = math.exp(-1.0 / (release * SR))
    out = np.zeros_like(x)
    prev = 0.0
    for i in range(0, len(x), 64):          # 64-sample blocks for speed
        blk = np.abs(x[i:i + 64]).max() if i + 64 <= len(x) else np.abs(x[i:]).max()
        c = a if blk > prev else r
        prev = c * prev + (1 - c) * blk
        out[i:i + 64] = prev
    return out


def build_music(total_s: float, section_starts: list[float], step1_start: float,
                step5_start: float = None, step5_end: float = None,
                close_start: float = None) -> np.ndarray:
    n = int(total_s * SR)
    t = np.arange(n) / SR
    music = np.zeros(n)

    # ---- drone: detuned low sines + slow LFO (fades in over 2s, out over last 4s)
    for f, amp in ((55.0, 0.50), (55.35, 0.28), (82.5, 0.16), (110.0, 0.10), (164.8, 0.04)):
        lfo = 1.0 + 0.18 * np.sin(2 * np.pi * 0.055 * t + f)
        music += amp * lfo * np.sin(2 * np.pi * f * t)
    # air: filtered noise
    rng = np.random.default_rng(7)
    noise = rng.standard_normal(n)
    lp = np.convolve(noise, np.ones(220) / 220, mode="same")     # crude low-pass
    music += 0.05 * lp

    # ---- sub hits at each section start
    for s in section_starts:
        i0 = int(s * SR)
        dur = int(0.55 * SR)
        if i0 >= n:
            continue
        tt = np.arange(dur) / SR
        sweep = np.sin(2 * np.pi * (52 * np.exp(-3.2 * tt) + 28) * tt)
        hit = sweep * np.exp(-6.5 * tt) * 0.55
        e = min(n, i0 + dur)
        music[i0:e] += hit[: e - i0]

    # ---- percussion (only after step1 starts): rim + kick on a 4.2s grid
    grid = 4.2
    tt0 = step1_start
    k = 0
    while tt0 + k * grid < total_s - 3:
        i0 = int((tt0 + k * grid) * SR)
        dur = int(0.16 * SR)
        tt = np.arange(dur) / SR
        kick = np.sin(2 * np.pi * (60 * np.exp(-9 * tt) + 40) * tt) * np.exp(-14 * tt) * 0.34
        if k % 2 == 1:                                        # rim on the off-beat
            rim = rng.standard_normal(dur) * np.exp(-26 * tt) * 0.10
            kick = kick + rim
        e = min(n, i0 + dur)
        music[i0:e] += kick[: e - i0]
        k += 1

    # ---- lift: octave-up pad that carries the identity beat (Q-02 fix)
    if step5_start is not None and step5_end is not None:
        env = np.clip((t - step5_start) / 3.0, 0, 1) * np.clip((step5_end + 1.5 - t) / 2.5, 0, 1)
        for f, amp in ((220.0, 0.10), (277.2, 0.05), (329.6, 0.035)):
            music += env * amp * (1.0 + 0.12 * np.sin(2 * np.pi * 0.11 * t)) * np.sin(2 * np.pi * f * t)
    # ---- final hit on "it dies today"
    if close_start is not None:
        i0 = int(close_start * SR)
        dur = int(0.9 * SR)
        if i0 < n:
            tt = np.arange(dur) / SR
            hit = np.sin(2 * np.pi * (46 * np.exp(-2.4 * tt) + 26) * tt) * np.exp(-4.2 * tt) * 0.7
            e = min(n, i0 + dur)
            music[i0:e] += hit[: e - i0]

    # ---- section-based filter: reduce brightness during step3 (mirror beat)
    fade_in = np.clip(t / 2.0, 0, 1)
    fade_out = np.clip((total_s - t) / 4.0, 0, 1)
    return music * fade_in * fade_out


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    timeline = []
    cursor = 0.0
    for key, fname, gap_before, gap_after in SECTIONS:
        path = os.path.join(VO_DIR, fname)
        vo = decode(path)
        start = cursor + gap_before
        dur = len(vo) / SR
        timeline.append({"key": key, "start": round(start, 3), "dur": round(dur, 3),
                         "end": round(start + dur, 3), "file": fname})
        cursor = start + dur + gap_after

    total = round(cursor, 3)
    vo_track = np.zeros(int(total * SR))
    for sec in timeline:
        vo = decode(os.path.join(VO_DIR, sec["file"]))
        i0 = int(sec["start"] * SR)
        vo_track[i0:i0 + len(vo)] += vo[: max(0, len(vo_track) - i0)]

    starts = [s["start"] for s in timeline]
    music = build_music(total, starts, timeline[3]["start"],
                        timeline[7]["start"], timeline[7]["end"],
                        timeline[8]["start"]) * 0.16

    duck = 1.0 - 0.55 * np.clip(env_follower(vo_track) * 6, 0, 1)
    mix = vo_track * 0.95 + music * duck
    peak = np.abs(mix).max()
    if peak > 0.98:
        mix *= 0.98 / peak

    raw_wav = os.path.join(OUT_DIR, "pilot001_raw.wav")
    wav_write(raw_wav, mix)

    final_wav = os.path.join(OUT_DIR, "pilot001_mix.wav")
    subprocess.run([FF, "-v", "error", "-y", "-i", raw_wav,
                    "-af", "loudnorm=I=-14:TP=-1.0:LRA=11", "-ar", str(SR), final_wav], check=True)

    json.dump({"total": total, "sections": timeline},
              open(os.path.join(OUT_DIR, "timeline.json"), "w"), indent=2)

    print(f"total = {total}s ({int(total // 60)}:{total % 60:04.1f})")
    for s in timeline:
        print(f"  {s['key']:<9} {s['start']:7.2f} -> {s['end']:7.2f}  ({s['dur']:.2f}s)")
    print("wrote", final_wav)


if __name__ == "__main__":
    main()
