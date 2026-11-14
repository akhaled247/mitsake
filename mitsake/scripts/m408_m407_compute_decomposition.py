"""M-408: descriptive compute decomposition using M-407 public telemetry only."""

from __future__ import annotations

import argparse
import json
import math
import statistics
from collections import defaultdict
from pathlib import Path


def _summary(values: list[float]) -> dict:
    ordered = sorted(values)
    if not ordered:
        return {"count": 0, "mean": None, "median": None, "p90": None, "sum": 0.0}
    return {
        "count": len(ordered),
        "mean": statistics.fmean(ordered),
        "median": statistics.median(ordered),
        "p90": ordered[min(len(ordered) - 1, math.ceil(0.9 * len(ordered)) - 1)],
        "sum": sum(ordered),
    }


def _phase(bag_count: int) -> str:
    if bag_count > 30:
        return "bag_gt_30"
    if bag_count >= 8:
        return "bag_8_to_30"
    return "bag_le_7"


def _panel(path: Path) -> dict:
    doc = json.loads(path.read_text(encoding="utf-8"))
    diag = doc["search_diagnostics"]
    games = []
    for row in doc["games_detail"]:
        decisions = int(row.get("search_decisions", 0))
        full_ms = [float(x) for x in row.get("full_decision_wall_ms_by_decision", [])]
        native_ms = [float(x) for x in row.get("native_search_call_ms_by_decision", [])]
        games.append({
            "seed": int(row["seed"]),
            "search_decisions": decisions,
            "full_decision_ms_by_decision": full_ms,
            "native_search_ms_by_decision": native_ms,
            "full_decision_ms_total": sum(full_ms),
            "native_search_ms_total": sum(native_ms),
            "posterior_ms_total": 1000.0 * float(row.get("posterior_sampling_seconds", 0.0)),
            "posterior_updates": int(row.get("posterior_updates", 0)),
            "posterior_fallbacks": int(row.get("posterior_fallbacks", 0)),
            "posterior_particles": int(row.get("posterior_particles", 0)),
            "posterior_fallback_reasons": row.get("posterior_fallback_reasons", {}),
            "full_trials": int(row.get("depth2_trials_full", 0)),
            "fallback_trials": int(row.get("depth2_trials_fallback_depth1", 0)),
            "cap_hits": int(row.get("depth2_cap_hits", 0)),
            "deadline_overruns": int(row.get("decision_deadline_overrun_count", 0)),
            "deadline_overrun_ms": float(row.get("decision_deadline_overrun_ms_total", 0.0)),
        })
    return {
        "experiment_id": doc.get("experiment_id"),
        "search_diagnostics": {
            "search_decisions": int(diag["search_decisions_total"]),
            "full_decision_ms_total": float(diag["full_decision_wall_ms_total"]),
            "native_search_ms_total": float(diag["native_search_call_ms_total"]),
            "posterior_ms_total": 1000.0 * float(diag["posterior_sampling_seconds_total"]),
            "full_trials": int(diag["depth2_trials_full_total"]),
            "fallback_trials": int(diag["depth2_trials_fallback_depth1_total"]),
            "cap_hits": int(diag["depth2_cap_hits_total"]),
            "deadline_overruns": int(diag["decision_deadline_overrun_count"]),
            "deadline_overrun_ms": float(diag["decision_deadline_overrun_ms_total"]),
            "posterior_updates": int(diag["posterior_updates_total"]),
            "posterior_fallbacks": int(diag["posterior_fallbacks_total"]),
            "posterior_particles": int(diag["posterior_particles_total"]),
            "posterior_fallback_reasons": diag.get("posterior_fallback_reasons", {}),
        },
        "games": games,
    }


def _trace(path: Path) -> dict:
    by_game: dict[tuple[int, int], list[dict]] = defaultdict(list)
    with path.open(encoding="utf-8") as stream:
        for line in stream:
            if not line.strip():
                continue
            row = json.loads(line)
            if row.get("agent_id") != "search":
                continue
            key = (int(row["seed"]), int(row["game_index"]))
            by_game[key].append({
                "turn_index": int(row["turn_index"]),
                "bag_count": int(row["bag_count_before"]),
                "elapsed_ms": float(row["decision_elapsed_ms"]),
            })
    flat = [row for rows in by_game.values() for row in rows]
    phases: dict[str, list[float]] = defaultdict(list)
    for row in flat:
        phases[_phase(row["bag_count"])].append(row["elapsed_ms"])
    return {
        "search_decisions": len(flat),
        "elapsed_ms": _summary([row["elapsed_ms"] for row in flat]),
        "elapsed_ms_by_phase": {key: _summary(value) for key, value in sorted(phases.items())},
        "games": {
            f"{seed}:{game_index}": {
                "search_decisions": len(rows),
                "trace_elapsed_ms": sum(row["elapsed_ms"] for row in rows),
                "phase_counts": dict(sorted(
                    (phase, sum(_phase(row["bag_count"]) == phase for row in rows))
                    for phase in ("bag_gt_30", "bag_8_to_30", "bag_le_7")
                )),
            }
            for (seed, game_index), rows in sorted(by_game.items())
        },
    }


def analyze(control_panel: Path, treatment_panel: Path, control_trace: Path, treatment_trace: Path) -> dict:
    arms = {
        "control": {"panel": _panel(control_panel), "trace": _trace(control_trace)},
        "treatment": {"panel": _panel(treatment_panel), "trace": _trace(treatment_trace)},
    }
    for name, arm in arms.items():
        if arm["panel"]["search_diagnostics"]["search_decisions"] != arm["trace"]["search_decisions"]:
            raise ValueError(f"M-408 invalid: search decision count mismatch for {name}")
        for game in arm["panel"]["games"]:
            key = f"{game['seed']}:{game['seed'] - 20267130}"
            trace_game = arm["trace"]["games"].get(key)
            if trace_game is None or trace_game["search_decisions"] != game["search_decisions"]:
                raise ValueError(f"M-408 invalid: per-game decision count mismatch for {name} seed {game['seed']}")
            game["trace_elapsed_ms"] = trace_game["trace_elapsed_ms"]
            game["trace_minus_panel_full_decision_ms"] = (
                trace_game["trace_elapsed_ms"] - game["full_decision_ms_total"]
            )
            game["phase_counts"] = trace_game["phase_counts"]

    control = arms["control"]["panel"]["search_diagnostics"]
    treatment = arms["treatment"]["panel"]["search_diagnostics"]
    arms["comparison"] = {
        "full_decision_ms_total_delta_treatment_minus_control": treatment["full_decision_ms_total"] - control["full_decision_ms_total"],
        "full_decision_ms_per_decision_delta": (
            treatment["full_decision_ms_total"] / treatment["search_decisions"]
            - control["full_decision_ms_total"] / control["search_decisions"]
        ),
        "trace_elapsed_ms_per_decision_delta": (
            arms["treatment"]["trace"]["elapsed_ms"]["mean"]
            - arms["control"]["trace"]["elapsed_ms"]["mean"]
        ),
        "posterior_ms_total_delta": treatment["posterior_ms_total"] - control["posterior_ms_total"],
        "native_search_ms_total_delta": treatment["native_search_ms_total"] - control["native_search_ms_total"],
        "search_decision_count_delta": treatment["search_decisions"] - control["search_decisions"],
        "full_trials_delta": treatment["full_trials"] - control["full_trials"],
        "fallback_trials_delta": treatment["fallback_trials"] - control["fallback_trials"],
        "deadline_overrun_count_delta": treatment["deadline_overruns"] - control["deadline_overruns"],
    }
    return {
        "schema_version": 1,
        "experiment_id": "M-408",
        "status": "COMPLETE_RETROSPECTIVE_DESCRIPTIVE",
        "interpretation_limit": "M-407 public-trace compute decomposition only; no strength inference or gate revision.",
        "arms": arms,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--control-panel", type=Path, required=True)
    parser.add_argument("--treatment-panel", type=Path, required=True)
    parser.add_argument("--control-trace", type=Path, required=True)
    parser.add_argument("--treatment-trace", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = analyze(args.control_panel, args.treatment_panel, args.control_trace, args.treatment_trace)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in result.items() if key != "arms"}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
