from __future__ import annotations

import ctypes
import math
import wave
from pathlib import Path

import numpy as np


class Espeak:
    """Small offline eSpeak NG wrapper for original review narration."""

    def __init__(self, voice: str = "en-us", rate: int = 150, pitch: int = 43):
        import espeakng_loader
        self.lib = ctypes.CDLL(espeakng_loader.get_library_path())
        self.callback_type = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_void_p, ctypes.c_int, ctypes.c_void_p)
        self.chunks: list[bytes] = []
        @self.callback_type
        def callback(wav, samples, events):
            if samples > 0 and wav:
                self.chunks.append(ctypes.string_at(wav, samples * 2))
            return 0
        self.callback = callback
        self.lib.espeak_Initialize.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_char_p, ctypes.c_int]
        self.lib.espeak_Initialize.restype = ctypes.c_int
        self.lib.espeak_SetSynthCallback.argtypes = [self.callback_type]
        self.lib.espeak_SetSynthCallback.restype = None
        self.lib.espeak_SetVoiceByName.argtypes = [ctypes.c_char_p]
        self.lib.espeak_SetVoiceByName.restype = ctypes.c_int
        self.lib.espeak_SetParameter.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_int]
        self.lib.espeak_SetParameter.restype = ctypes.c_int
        self.lib.espeak_Synth.argtypes = [ctypes.c_void_p, ctypes.c_size_t, ctypes.c_uint, ctypes.c_int, ctypes.c_uint, ctypes.c_uint, ctypes.c_void_p, ctypes.c_void_p]
        self.lib.espeak_Synth.restype = ctypes.c_int
        self.lib.espeak_Synchronize.argtypes = []
        self.lib.espeak_Synchronize.restype = ctypes.c_int
        self.rate = self.lib.espeak_Initialize(1, 0, str(Path(espeakng_loader.get_data_path()).parent).encode(), 0)
        if self.rate <= 0 or self.lib.espeak_SetVoiceByName(voice.encode()) != 0:
            raise RuntimeError("Could not initialize eSpeak NG voice.")
        self.lib.espeak_SetParameter(1, rate, 0)
        self.lib.espeak_SetParameter(3, pitch, 0)
        self.lib.espeak_SetSynthCallback(self.callback)

    def synth(self, text: str) -> np.ndarray:
        self.chunks = []
        encoded = text.encode("utf-8")
        if self.lib.espeak_Synth(encoded, len(encoded) + 1, 0, 1, 0, 1, None, None) != 0:
            raise RuntimeError("eSpeak synthesis failed.")
        if self.lib.espeak_Synchronize() != 0:
            raise RuntimeError("eSpeak synchronization failed.")
        data = np.frombuffer(b"".join(self.chunks), dtype="<i2").astype(np.float32) / 32768
        active = np.where(np.abs(data) > 0.008)[0]
        if not len(active):
            return np.zeros(0, dtype=np.float32)
        start = max(0, int(active[0]) - int(self.rate * 0.03))
        end = min(len(data), int(active[-1]) + int(self.rate * 0.08))
        return data[start:end]


def fit(data: np.ndarray, source_rate: int, target_rate: int, duration: float) -> np.ndarray:
    if not len(data):
        return np.zeros(int(duration * target_rate), dtype=np.float32)
    desired = int(duration * target_rate)
    original = np.arange(len(data)) / source_rate
    natural = len(data) / source_rate
    if natural <= duration:
        target = np.arange(int(natural * target_rate)) / target_rate
        result = np.zeros(desired, dtype=np.float32)
        result[:len(target)] = np.interp(target, original, data).astype(np.float32)
    else:
        target = np.linspace(0, original[-1], desired)
        result = np.interp(target, original, data).astype(np.float32)
    fade = min(int(target_rate * 0.025), len(result) // 3)
    if fade:
        result[:fade] *= np.linspace(0, 1, fade)
        result[-fade:] *= np.linspace(1, 0, fade)
    return result


def write_wav(path: Path, samples: np.ndarray, rate: int = 22050) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    samples = np.clip(samples, -1, 1)
    with wave.open(str(path), "wb") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(rate)
        handle.writeframes((samples * 32767).astype("<i2").tobytes())


def soundtrack(duration: float, rate: int = 22050) -> np.ndarray:
    time = np.arange(int(duration * rate), dtype=np.float32) / rate
    notes = [73.416, 87.307, 110.0, 130.813]
    music = np.zeros_like(time)
    for index, frequency in enumerate(notes):
        start = index * 10.5
        local = time - start
        envelope = np.where((local >= 0) & (local < 12), np.sin(np.clip(local / 12, 0, 1) * math.pi) ** 2, 0)
        music += envelope * (0.035 * np.sin(2 * math.pi * frequency * time) + 0.012 * np.sin(2 * math.pi * frequency * 2 * time))
    for beat in np.arange(0.5, duration, 1.5):
        local = time - beat
        safe_local = np.clip(local, 0, 0.3)
        envelope = np.where((local >= 0) & (local < 0.3), np.exp(-safe_local * 17) * np.sin(safe_local / 0.3 * math.pi), 0)
        music += envelope * 0.065 * np.sin(2 * math.pi * 48 * safe_local)
    fade = np.minimum(1, time / 1.2) * np.minimum(1, (duration - time) / 1.5)
    return (music * fade).astype(np.float32)


def narration(segments: list[dict], duration: float, rate: int = 22050) -> tuple[np.ndarray, list[dict]]:
    engine = Espeak()
    output = np.zeros(int(duration * rate), dtype=np.float32)
    reports = []
    for segment in segments:
        data = engine.synth(segment["text"])
        slot = segment["end"] - segment["start"]
        fitted = fit(data, engine.rate, rate, slot)
        start = int(segment["start"] * rate)
        end = min(len(output), start + len(fitted))
        output[start:end] += fitted[:end-start] * 0.82
        reports.append({"text": segment["text"], "start": segment["start"], "end": segment["end"], "natural_seconds": round(len(data) / engine.rate, 3), "slot_seconds": round(slot, 3)})
    return output, reports
