from __future__ import annotations

from pathlib import Path

from .common import ROOT, safe_id, utc_now, write_json

WEIGHTS = {"clarity": 20, "psychological": 20, "visual": 15, "hook": 15, "retention": 15, "originality": 10, "consistency": 5}
ROLES = [
    ("researcher", "research", [], "sources and gaps"),
    ("video_analyst", "analyze references", ["researcher"], "evidence and frame manifest"),
    ("scriptwriter", "write 3 scenarios", ["researcher", "video_analyst"], "3 scripts and hooks"),
    ("storyboard_artist", "shot-by-shot storyboard", ["scriptwriter"], "storyboard and editing sheet"),
    ("motion_designer", "assets and motion", ["storyboard_artist"], "blocking and polished motion"),
    ("vo_director", "voice and timing", ["scriptwriter"], "VO script and audio"),
    ("editor", "edit and render", ["motion_designer", "vo_director"], "render and subtitles"),
    ("qa_critic", "critique and verify", ["editor"], "3 strengths, 2 fixes, technical QA"),
    ("seo_thumbnail", "SEO and 3-5 thumbnails", ["qa_critic"], "publish package after approval"),
    ("publisher", "wait for explicit approval", ["seo_thumbnail"], "no automatic publication"),
]


def score(scores: dict[str, int]) -> tuple[float, dict[str, int]]:
    normalized = {key: int(scores.get(key, 3)) for key in WEIGHTS}
    if any(value < 1 or value > 5 for value in normalized.values()):
        raise ValueError("Scores must be 1–5.")
    total = sum(normalized[key] * weight for key, weight in WEIGHTS.items()) / 5
    return round(total, 2), normalized


def parse_scores(raw: str | None) -> dict[str, int]:
    if not raw:
        return {}
    result = {}
    for item in raw.split(","):
        key, value = item.split("=", 1)
        key = key.strip().lower()
        if key not in WEIGHTS:
            raise ValueError(f"Unknown scoring key: {key}")
        result[key] = int(value)
    return result


def decide(scores: dict[str, int] | None = None, retention: float | None = None, ctr: float | None = None, cost: float | None = None, budget: float = 100) -> dict:
    total, normalized = score(scores or {})
    reasons = []
    if total >= 80:
        recommendation = "proceed"
    elif total >= 60:
        recommendation = "revise"
    else:
        recommendation = "reject"
    if retention is not None and retention < 0.30:
        reasons.append("Retention below proposed review threshold (0.30); inspect hook and pacing.")
        recommendation = "revise"
    if ctr is not None and ctr < 0.02:
        reasons.append("CTR below proposed review threshold (0.02); test thumbnail/title.")
        recommendation = "revise"
    if cost is not None and cost > budget:
        reasons.append("Estimated production cost exceeds budget; simplify assets or scope.")
        recommendation = "revise"
    if not reasons:
        reasons.append("Editorial score only; no channel performance benchmark is assumed.")
    return {"recommendation": recommendation, "score": total, "scores": normalized, "retention": retention, "ctr": ctr, "cost": cost, "budget": budget, "reasons": reasons, "publish": False}


def plan(idea: str, project_id: str, scores: dict[str, int] | None = None, audience: str = "English-speaking self-improvement audience") -> dict:
    project_id = safe_id(project_id)
    total, normalized = score(scores or {})
    tasks = [{"id": role, "task": task, "depends_on": deps, "output": output, "status": "pending"} for role, task, deps, output in ROLES]
    scenarios = [
        {"id": "A", "name": "Direct challenge", "hook": f"What if {idea.lower().rstrip('.')} could start with one action?", "structure": "Hook → friction → micro-action → payoff → CTA", "risk": "Generic if no concrete visual"},
        {"id": "B", "name": "Symbolic transformation", "hook": f"The smallest switch behind {idea.lower().rstrip('.')}.", "structure": "Symbol → obstacle → switch → evidence → CTA", "risk": "Metaphor must remain readable"},
        {"id": "C", "name": "Contrast / before-after", "hook": f"Before you try to change everything: {idea.lower().rstrip('.')}.", "structure": "Before → friction → one choice → after → CTA", "risk": "Avoid overclaiming results"},
    ]
    result = {"id": project_id, "idea": idea, "audience": audience, "created_at": utc_now(), "status": "planned", "approval": "pending", "score": total, "scores": normalized, "weights": WEIGHTS, "scoring_source": "explicit" if scores else "default_3_out_of_5_not_evidence", "decision": decide(normalized), "roles": tasks, "scenarios": scenarios, "publish": False}
    output = ROOT / "09_Projects" / project_id / "orchestration.json"
    write_json(output, result)
    lines = [f"# {idea}", "", f"- ID: `{project_id}`", f"- Audience: {audience}", f"- Score: {total}/100 ({result['scoring_source']})", "- Approval: pending; publication disabled.", "", "## Scenarios", ""]
    for item in scenarios:
        lines.extend([f"### {item['id']} — {item['name']}", f"- Hook: {item['hook']}", f"- Structure: {item['structure']}", f"- Risk: {item['risk']}", ""])
    lines.extend(["## Tasks", ""])
    lines.extend(f"- [ ] `{task['id']}` — {task['task']} → {task['output']}" for task in tasks)
    (output.parent / "plan.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return result
