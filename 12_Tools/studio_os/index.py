from __future__ import annotations

import math
import re
import sqlite3
from collections import Counter
from pathlib import Path

from .common import ROOT, relative

DB = ROOT / "12_Tools/.cache/semantic-index.sqlite3"
DIRECTORIES = ["00_Governance", "01_Channel_Intelligence", "04_Transcripts_Audio", "05_Micro_Analysis", "06_Style_Skill", "08_Prompt_Library", "09_Projects", "10_Reviews_Critique", "13_Knowledge_Base", "14_Thumbnails", "15_Experiments_Pilot", "knowledge", "projects"]
STOP = set("the a an and or of to in is are for with this that it you your on at by from as be was were into not do does how what when why where who into our their can will one two three so but if all عن من في إلى على هو هي هذا هذه و أو أن لا ما كل كيف إلى".split())
SYNONYMS = {
    "focus": "attention concentration discipline", "attention": "focus concentration", "discipline": "habit consistency routine focus", "habit": "routine discipline consistency", "procrastination": "avoidance hesitation start", "hesitation": "procrastination avoidance", "action": "movement start execution", "movement": "action motion", "motion": "animation movement", "live": "footage live-action video", "footage": "live-action clip video", "clip": "footage scene shot", "scene": "shot frame", "frame": "scene shot", "retention": "pacing hook", "hook": "opening retention", "thumbnail": "cover ctr", "cover": "thumbnail", "color": "palette grading", "palette": "color", "voice": "vo narration audio", "narration": "voice vo", "audio": "sound voice music", "sound": "audio sfx", "fear": "anxiety hesitation", "anxiety": "fear", "start": "begin action", "begin": "start action", "تركيز": "focus attention", "انضباط": "discipline habit", "عادات": "habit routine", "تسويف": "procrastination hesitation", "لقطة": "shot scene footage", "لقطات": "shot scene footage", "صوت": "voice narration", "حركة": "motion animation", "غلاف": "thumbnail cover", "خوف": "fear anxiety",
}


def tokenize(text: str) -> list[str]:
    return [token for token in re.findall(r"[A-Za-z0-9]+|[\u0600-\u06ff]+", text.lower()) if len(token) > 1 and token not in STOP]


def expand(tokens: list[str]) -> list[str]:
    expanded = list(tokens)
    for token in tokens:
        expanded.extend(SYNONYMS.get(token, "").split())
    return expanded


def vector(text: str) -> Counter:
    return Counter(expand(tokenize(text)))


def cosine(left: Counter, right: Counter) -> float:
    dot = sum(value * right.get(key, 0) for key, value in left.items())
    denominator = math.sqrt(sum(value * value for value in left.values()) * sum(value * value for value in right.values()))
    return dot / denominator if denominator else 0.0


def inverse_document_frequency(documents: list[str]) -> dict[str, float]:
    frequencies = Counter()
    for document in documents:
        frequencies.update(set(expand(tokenize(document))))
    size = len(documents)
    return {term: math.log((size + 1) / (count + 1)) + 1 for term, count in frequencies.items()}


def weighted_vector(text: str, idf: dict[str, float]) -> Counter:
    return Counter({term: count * idf.get(term, 1.0) for term, count in vector(text).items()})


def iter_documents():
    for directory in DIRECTORIES:
        base = ROOT / directory
        if not base.exists():
            continue
        for path in sorted(base.rglob("*")):
            if not path.is_file() or path.suffix.lower() not in {".md", ".json", ".srt", ".txt"}:
                continue
            if path.name in {"package-lock.json", "semantic-index.sqlite3"} or path.stat().st_size > 1_000_000:
                continue
            if path.name == "OFL.txt" or path.name.endswith("-OFL.txt"):
                continue
            try:
                text = path.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                continue
            title = next((line.lstrip("# ") for line in text.splitlines() if line.startswith("# ")), path.stem)
            yield relative(path), title, text, path.suffix.lstrip(".")


def connect(db: Path = DB):
    db.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(db)
    connection.execute("CREATE VIRTUAL TABLE IF NOT EXISTS documents USING fts5(id UNINDEXED, title, body, kind UNINDEXED, tokenize='unicode61')")
    return connection


def rebuild(db: Path = DB) -> int:
    with connect(db) as connection:
        connection.execute("DELETE FROM documents")
        rows = list(iter_documents())
        connection.executemany("INSERT INTO documents(id,title,body,kind) VALUES (?,?,?,?)", rows)
    return len(rows)


def search(query: str, limit: int = 8, db: Path = DB):
    if not db.exists():
        rebuild(db)
    terms = list(dict.fromkeys(expand(tokenize(query))))
    fts_query = " OR ".join('"' + term.replace('"', '""') + '"' for term in terms if term)
    with connect(db) as connection:
        if fts_query:
            rows = connection.execute("SELECT id,title,body,kind,bm25(documents) AS score FROM documents WHERE documents MATCH ? ORDER BY score LIMIT ?", (fts_query, max(limit * 8, 20))).fetchall()
        else:
            rows = []
        all_docs = connection.execute("SELECT body FROM documents").fetchall()
        if not rows:
            rows = [(row[0], row[1], row[2], row[3], 0.0) for row in connection.execute("SELECT id,title,body,kind FROM documents")]
    idf = inverse_document_frequency([row[0] for row in all_docs])
    query_vector = weighted_vector(query, idf)
    ranked = []
    for path, title, body, kind, bm25 in rows:
        similarity = cosine(query_vector, weighted_vector(title + " " + body, idf))
        lexical = 1 / (1 + abs(bm25)) if bm25 else 0
        original = tokenize(query)
        headings = " ".join(line for line in body.splitlines() if line.startswith("#"))
        heading_tokens = set(tokenize(headings))
        heading_bonus = sum(term in heading_tokens for term in original) / max(1, len(original))
        score = 0.65 * similarity + 0.20 * lexical + 0.35 * heading_bonus
        if score <= 0:
            continue
        lines = [line.strip() for line in body.splitlines() if line.strip() and not line.startswith("#")]
        snippet = next((line for line in lines if any(term in line.lower() for term in terms)), lines[0] if lines else "")
        ranked.append({"path": path, "title": title, "kind": kind, "score": round(score, 4), "snippet": snippet[:260]})
    return sorted(ranked, key=lambda row: (-row["score"], row["path"]))[:limit]
