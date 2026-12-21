"""Descriptive public bag-phase accounting for the completed M1245 panel."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from collections import defaultdict
from pathlib import Path
from typing import Any


PHASES = ("empty", "one", "low", "mid_high")
HIDDEN_FIELDS = frozenset(
    {
        "acting_rack_before",
        "public_view_before",
        "search_rack",
        "macondo_rack",
        "rack_before",
        "rack_after",
    }
)


def bag_phase(bag_count: int) -> str:
    if bag_count < 0:
        raise ValueError("bag count cannot be negative")
    if bag_count == 0:
        return "empty"
    if bag_count == 1:
        return "one"
    if bag_count <= 7:
        return "low"
    return "mid_high"


def analyze(panel: dict[str, Any], turns: list[dict[str, Any]], audit: dict[str, Any]) -> dict[str, Any]:
    if audit.get("stage") != "integrity_pass_strength_summary_complete":
        raise ValueError("M1245 independent audit did not pass")
    if panel.get("experiment_id") != "M1245" or panel.get("scheduled_games") != 200:
        raise ValueError("expected the complete registered M1245 panel")
    details = panel.get("games_detail")
    if not isinstance(details, list) or len(details) != 200:
        raise ValueError("panel summary must contain all 200 games")
    final_spreads: dict[int, float] = {}
    for row in details:
        index = row.get("index")
        if not isinstance(index, int) or index in final_spreads or not 0 <= index < 200:
            raise ValueError("invalid or duplicate panel game index")
        score_a, score_b = row.get("score_a"), row.get("score_b")
        if not isinstance(score_a, int) or not isinstance(score_b, int):
            raise ValueError(f"missing final score at game {index}")
        final_spreads[index] = float(score_a - score_b)
    if set(final_spreads) != set(range(200)):
        raise ValueError("panel game indices are incomplete")

    time_by_phase: dict[str, dict[str, list[float]]] = {
        phase: {"mitsake": [], "macondo": []} for phase in PHASES
    }
    contributions: dict[int, dict[str, float]] = {
        index: {phase: 0.0 for phase in PHASES} for index in range(200)
    }
    search_fallbacks: dict[str, dict[str, int]] = {
        phase: {"exact_endgame": 0, "bagless_horizon": 0} for phase in PHASES
    }
    turn_counts: dict[str, dict[str, int]] = {
        phase: {"mitsake": 0, "macondo": 0} for phase in PHASES
    }
    seen_game: set[int] = set()

    for event in turns:
        if any(key in event for key in HIDDEN_FIELDS):
            raise ValueError("turn stream contains a hidden rack or public-view field")
        index = event.get("game_index")
        if not isinstance(index, int) or index not in final_spreads:
            raise ValueError("turn references an unknown game index")
        if event.get("event_type") != "completed_decision":
            raise ValueError("turn stream contains a noncompleted decision")
        bag = event.get("bag_count_before")
        elapsed = event.get("decision_elapsed_ms")
        before, after = event.get("spread_search_before"), event.get("spread_search_after")
        actor = "mitsake" if event.get("agent_id") == "search" else "macondo" if event.get("agent_id") == "macondo-zig-auto" else None
        if not isinstance(bag, int) or bag < 0:
            raise ValueError(f"missing/invalid public bag count at game {index}")
        if not isinstance(elapsed, (int, float)) or not math.isfinite(elapsed) or elapsed < 0:
            raise ValueError(f"missing/invalid decision time at game {index}")
        if not isinstance(before, (int, float)) or not isinstance(after, (int, float)):
            raise ValueError(f"missing/invalid spread transition at game {index}")
        if actor is None:
            raise ValueError(f"unknown actor at game {index}")
        phase = bag_phase(bag)
        time_by_phase[phase][actor].append(float(elapsed))
        turn_counts[phase][actor] += 1
        contributions[index][phase] += float(after) - float(before)
        seen_game.add(index)
        if actor == "mitsake":
            provenance = event.get("search_fallback_provenance") or {}
            if not isinstance(provenance, dict):
                raise ValueError(f"invalid search provenance at game {index}")
            search_fallbacks[phase]["exact_endgame"] += int(bool(provenance.get("exact_endgame_fallback", False)))
            search_fallbacks[phase]["bagless_horizon"] += int(bool(provenance.get("bagless_horizon_fallback", False)))

    if seen_game != set(range(200)):
        raise ValueError("turn stream does not cover all 200 games")
    per_game = []
    for index in range(200):
        bands = contributions[index]
        total = sum(bands.values())
        if abs(total - final_spreads[index]) > 0.01:
            raise ValueError(f"phase contributions do not reconcile at game {index}: {total} != {final_spreads[index]}")
        per_game.append({"game_index": index, "final_spread": final_spreads[index], "phase_spread_contributions": bands})

    phase_summary = {}
    for phase in PHASES:
        phase_summary[phase] = {
            "decision_counts": turn_counts[phase],
            "decision_wall_ms": {
                actor: _time_summary(time_by_phase[phase][actor])
                for actor in ("mitsake", "macondo")
            },
            "mitsake_fallback_counts": search_fallbacks[phase],
            "phase_spread_contribution": _contribution_summary(
                [row["phase_spread_contributions"][phase] for row in per_game]
            ),
        }
    return {
        "experiment_id": "M1245",
        "stage": "descriptive_bag_phase_accounting_no_strength_inference",
        "diagnostic_preregistration": "M1245_phase_contribution_diagnostic_preregistration.md",
        "game_count": 200,
        "phase_definitions": {"empty": "bag=0", "one": "bag=1", "low": "bag=2..7", "mid_high": "bag>=8"},
        "phase_summary": phase_summary,
        "per_game": per_game,
    }


def _time_summary(values: list[float]) -> dict[str, float | int | None]:
    if not values:
        return {"count": 0, "mean_ms": None, "median_ms": None, "p90_ms": None}
    ordered = sorted(values)
    n = len(ordered)
    return {
        "count": n,
        "mean_ms": sum(ordered) / n,
        "median_ms": (ordered[(n - 1) // 2] + ordered[n // 2]) / 2,
        "p90_ms": ordered[math.ceil(0.9 * n) - 1],
    }


def _contribution_summary(values: list[float]) -> dict[str, float | int]:
    return {
        "games_positive": sum(value > 0.01 for value in values),
        "games_zero": sum(abs(value) <= 0.01 for value in values),
        "games_negative": sum(value < -0.01 for value in values),
        "mean_spread_points": sum(values) / len(values),
    }


def _read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows = []
    with path.open("r", encoding="utf-8") as stream:
        for line_number, line in enumerate(stream, 1):
            if not line.strip():
                continue
            value = json.loads(line)
            if not isinstance(value, dict):
                raise ValueError(f"{path}:{line_number}: expected a JSON object")
            rows.append(value)
    return rows


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--panel", type=Path, required=True)
    parser.add_argument("--turns", type=Path, required=True)
    parser.add_argument("--audit", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(argv)
    panel = json.loads(args.panel.read_text(encoding="utf-8"))
    audit = json.loads(args.audit.read_text(encoding="utf-8"))
    result = analyze(panel, _read_jsonl(args.turns), audit)
    result["input_sha256"] = {
        name: hashlib.sha256(path.read_bytes()).hexdigest()
        for name, path in (("panel", args.panel), ("turns", args.turns), ("audit", args.audit))
    }
    preregistration = (
        Path(__file__).resolve().parents[2]
        / "ai-vault-scrabble"
        / "AI_Vault"
        / "experiments"
        / "M1245_phase_contribution_diagnostic_preregistration.md"
    )
    result["analysis_source_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    result["preregistration_sha256"] = hashlib.sha256(preregistration.read_bytes()).hexdigest()
    args.out.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
