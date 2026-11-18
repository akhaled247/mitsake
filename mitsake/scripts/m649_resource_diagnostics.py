"""Preregistered non-strength runtime/work-count summaries for M649."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"


def percentile(values: list[float], q: float) -> float | None:
    if not values:
        return None
    ordered = sorted(values)
    position = (len(ordered) - 1) * q
    lo = int(position)
    hi = min(lo + 1, len(ordered) - 1)
    weight = position - lo
    return ordered[lo] * (1.0 - weight) + ordered[hi] * weight


def summarize(panel: dict) -> dict:
    games = panel["games_detail"]
    decisions = [float(x) for g in games for x in g.get("full_decision_wall_ms_by_decision", [])]
    full = sum(int(g.get("depth2_trials_full", 0)) for g in games)
    fallback = sum(int(g.get("depth2_trials_fallback_depth1", 0)) for g in games)
    return {
        "games": len(games),
        "total_wall_seconds": float(panel["total_wall_seconds"]),
        "search_decisions": sum(int(g.get("search_decisions", 0)) for g in games),
        "completed_depth2_trials": full,
        "fallback_depth1_trials": fallback,
        "fallback_fraction_of_completed_plus_fallback": fallback / (full + fallback) if full + fallback else None,
        "decision_overruns": sum(int(g.get("decision_deadline_overrun_count", 0)) for g in games),
        "decision_overrun_gt100ms": sum(int(g.get("decision_deadline_overrun_gt100ms_count", 0)) for g in games),
        "decision_wall_ms_median": percentile(decisions, 0.50),
        "decision_wall_ms_p95": percentile(decisions, 0.95),
        "decision_wall_ms_max": max(decisions, default=None),
    }


def main() -> None:
    analysis = json.loads((EXP / "M-649_screen_analysis.json").read_text(encoding="utf-8"))
    if not analysis.get("integrity_passed"):
        raise SystemExit("M649 failed integrity; no diagnostic summary permitted")
    result = {
        "experiment_id": "M-649",
        "scope": "preregistered resource diagnostics only; no strength endpoint recomputation",
        "control": summarize(json.loads((EXP / "M-649_control_panel.json").read_text(encoding="utf-8"))),
        "treatment": summarize(json.loads((EXP / "M-649_treatment_panel.json").read_text(encoding="utf-8"))),
    }
    (EXP / "M-649_resource_diagnostics.json").write_text(
        json.dumps(result, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
