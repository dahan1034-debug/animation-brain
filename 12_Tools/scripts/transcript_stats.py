#!/usr/bin/env python3
"""
transcript_stats.py — text-layer forensics for a script/VO transcript.

Computed (real numbers, not guesses):
  * word count, sentence count, avg/median sentence length
  * speaking rate (WPM) = words / duration * 60
  * hook window: words spoken in the first 3s and 5s (at the measured WPM)
  * imperative ratio ("do/don't/stop/start…") — a proxy for command-density
  * second-person density ("you/your") — proxy for direct address
  * emotional-lexicon hits (fear/pain/shame vs. power/growth) — proxy for valence
  * beat map: for each detected marker (e.g. "Step one", "Step two"…, "Subscribe")
    an estimated timestamp = (words_before / total_words) * duration
  * readability (Flesch reading ease, English approximation)

Usage:
  python3 transcript_stats.py TRANSCRIPT.txt --duration 162 --out report.json \
      [--markers "step one,step two,subscribe"]
"""

from __future__ import annotations

import argparse
import json
import re
import statistics
import sys

VOWELS = "aeiouy"
FEAR = {"fear", "pain", "scared", "weak", "weakness", "regret", "shame", "lazy",
        "silent", "suffer", "hate", "die", "dies", "enemy", "fight", "war", "hurt"}
POWER = {"strength", "power", "clarity", "growth", "warrior", "warriors", "machine",
         "discipline", "obey", "submit", "win", "victory", "hard", "action", "identity"}
IMPERATIVE = {"do", "don't", "stop", "start", "go", "make", "kill", "destroy", "quit",
              "build", "become", "choose", "watch", "remember", "take", "act"}


def syllables(word: str) -> int:
    w = word.lower()
    w = re.sub(r"[^a-z]", "", w)
    if not w:
        return 0
    groups = re.findall(f"[{VOWELS}]+", w)
    n = len(groups)
    if w.endswith("e") and n > 1:
        n -= 1
    return max(1, n)


def analyse(text: str, duration: float, markers: list[str]) -> dict:
    clean = re.sub(r"\s+", " ", text).strip()
    words = re.findall(r"[A-Za-z']+", clean)
    n_words = len(words)
    wpm = round(n_words / duration * 60, 1) if duration else None
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", clean) if s.strip()]
    sent_lens = [len(re.findall(r"[A-Za-z']+", s)) for s in sentences]
    lower = [w.lower() for w in words]

    hook_3s = round(wpm / 60 * 3) if wpm else None
    hook_5s = round(wpm / 60 * 5) if wpm else None

    beats = []
    for m in markers:
        pat = re.compile(re.escape(m), re.IGNORECASE)
        found = pat.search(clean)
        if not found:
            beats.append({"marker": m, "found": False})
            continue
        before = clean[: found.start()]
        w_before = len(re.findall(r"[A-Za-z']+", before))
        est = round(w_before / n_words * duration, 2) if n_words else None
        beats.append(
            {
                "marker": m,
                "found": True,
                "word_index": w_before,
                "pct_through": round(w_before / n_words * 100, 1),
                "est_time_s": est,
            }
        )

    half = n_words // 2
    asl = round(statistics.mean(sent_lens), 2) if sent_lens else None
    asw = round(statistics.mean([syllables(w) for w in words]), 2) if words else None
    flesch = round(206.835 - 1.015 * (asl or 0) - 84.6 * (asw or 0), 1) if words else None

    return {
        "duration_s": duration,
        "words": n_words,
        "unique_words": len(set(lower)),
        "type_token_ratio": round(len(set(lower)) / n_words, 3) if n_words else None,
        "wpm": wpm,
        "sentences": len(sentences),
        "avg_sentence_words": asl,
        "median_sentence_words": round(statistics.median(sent_lens), 2) if sent_lens else None,
        "shortest_sentence_words": min(sent_lens) if sent_lens else None,
        "longest_sentence_words": max(sent_lens) if sent_lens else None,
        "hook_window": {"first_3s_words": hook_3s, "first_5s_words": hook_5s},
        "you_density_pct": round(sum(1 for w in lower if w in {"you", "your", "you're", "yourself"}) / n_words * 100, 2) if n_words else None,
        "imperative_hits": sum(1 for w in lower if w in IMPERATIVE),
        "fear_hits": sum(1 for w in lower if w in FEAR),
        "power_hits": sum(1 for w in lower if w in POWER),
        "fear_power_ratio": round(sum(1 for w in lower if w in FEAR) / max(1, sum(1 for w in lower if w in POWER)), 2),
        "first_half_power_minus_fear": None,
        "flesch_reading_ease": flesch,
        "beats": beats,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("transcript")
    ap.add_argument("--duration", type=float, required=True)
    ap.add_argument("--out", default=None)
    ap.add_argument("--markers", default="step one,step two,step three,step four,step five,subscribe")
    a = ap.parse_args()
    text = open(a.transcript, encoding="utf-8").read()
    markers = [m.strip() for m in a.markers.split(",") if m.strip()]
    rep = analyse(text, a.duration, markers)
    payload = {"transcript": a.transcript, **rep}
    out = json.dumps(payload, ensure_ascii=False, indent=2)
    if a.out:
        open(a.out, "w", encoding="utf-8").write(out + "\n")
    print(out)


if __name__ == "__main__":
    main()
