"""M-406: timing and validity diagnostic for native deadline-aware inference."""

from __future__ import annotations

import json
import math
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.agents import SearchAgent  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scripts.m403_identical_state_compute_diagnostic import (  # noqa: E402
    REPETITIONS,
    WHOLE_CAP_SECONDS,
    _bootstrap_state_mean,
    _seed,
    select_states,
    sha256,
)

CONTROL = "observed_play_softmax_posterior"
TREATMENT = "observed_play_softmax_native_budgeted_posterior"


def run_arm(state: dict, model: str, seed: int) -> dict:
    agent = SearchAgent(
        seed=seed,
        candidates=12,
        trials=48,
        exact_endgame_tile_threshold=6,
        opponent_rack_model=model,
        reply_eval="max_score",
        rollout_utility="legacy",
        rollout_depth=2,
        rollout_depth_ms_cap=6000.0,
        candidate_pool="equity_score_union",
        depth2_objective="spread",
        depth2_transition="legacy",
        depth2_rack_sampling="uniform",
        search_clock_policy="flat",
        search_depth2_allocator="uniform",
        reject_score_sacrifice_override=True,
        total_decision_deadline_ms=6000.0,
        search_decision_deadline_reserve_ms=250.0,
    )
    agent._belief_previous_view = state["previous_view"]
    agent._belief_previous_move = state["previous_move"]
    started = time.perf_counter()
    agent.choose(state["current_view"])
    outer_ms = (time.perf_counter() - started) * 1000.0
    stats = agent.last_stats
    if stats is None:
        raise RuntimeError("search returned without SearchStats")
    values = {
        "full_decision_wall_ms": float(stats.full_decision_wall_ms),
        "outer_wall_ms": outer_ms,
        "posterior_ms": float(stats.posterior_sampling_seconds) * 1000.0,
        "posterior_updates": int(stats.posterior_updates),
        "posterior_particles": int(stats.posterior_particles),
        "posterior_ess": float(stats.posterior_effective_sample_size),
        "posterior_fallbacks": int(stats.posterior_fallbacks),
        "posterior_fallback_reason": stats.posterior_fallback_reason,
        "root_movegen_ms": float(stats.root_movegen_ms),
        "native_search_call_ms": float(stats.native_search_call_ms),
        "full_depth2_calls": int(stats.depth2_trials_full),
        "depth1_fallback_calls": int(stats.depth2_trials_fallback_depth1),
        "cap_hit": bool(stats.depth2_cap_hit),
        "decision_deadline_overrun_ms": float(stats.decision_deadline_overrun_ms),
    }
    for key, value in values.items():
        if isinstance(value, float) and (not math.isfinite(value) or value < 0):
            raise ValueError(f"invalid {key}={value}")
    if model == CONTROL and values["posterior_updates"] != 1:
        raise ValueError("fixed posterior control unexpectedly fell back")
    if model == TREATMENT and values["posterior_updates"] + values["posterior_fallbacks"] != 1:
        raise ValueError("budgeted posterior neither updated nor reported fallback")
    if model == TREATMENT and values["posterior_fallbacks"] and values["posterior_fallback_reason"] != "inference_budget_exhausted":
        raise ValueError("budgeted posterior failed for a reason other than its registered cutoff")
    return values


def run(trace_path: Path, audit_path: Path, output_path: Path) -> dict:
    if output_path.exists():
        raise FileExistsError(f"refusing to overwrite M-406 output: {output_path}")
    progress_path = output_path.with_suffix(output_path.suffix + ".progress.jsonl")
    if progress_path.exists():
        raise FileExistsError(f"refusing to overwrite M-406 progress: {progress_path}")
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    states = select_states(trace_path, audit_path, lexicon)
    started = time.perf_counter()
    manifest = {
        "kind": "manifest",
        "experiment_id": "M-406",
        "trace_sha256": sha256(trace_path),
        "audit_sha256": sha256(audit_path),
        "selected_states": [
            {key: value for key, value in state.items() if key not in ("previous_view", "previous_move", "current_view")}
            for state in states
        ],
    }
    progress_path.parent.mkdir(parents=True, exist_ok=True)
    progress_path.write_text(json.dumps(manifest) + "\n", encoding="utf-8")

    warm_seed = _seed(states[0]["seed"], states[0]["game_index"], states[0]["current_turn_index"], -1)
    run_arm(states[0], CONTROL, warm_seed)
    run_arm(states[0], TREATMENT, warm_seed)

    pairs = []
    for state_index, state in enumerate(states):
        for repetition in range(REPETITIONS):
            if time.perf_counter() - started > WHOLE_CAP_SECONDS:
                raise TimeoutError("M-406 exceeded frozen 600s whole-run cap")
            seed = _seed(state["seed"], state["game_index"], state["current_turn_index"], repetition)
            order = (CONTROL, TREATMENT)
            if (state_index + repetition) % 2:
                order = tuple(reversed(order))
            arms = {model: run_arm(state, model, seed) for model in order}
            record = {
                "state_index": state_index,
                **{key: value for key, value in state.items() if key not in ("previous_view", "previous_move", "current_view")},
                "repetition": repetition,
                "order": list(order),
                "control": arms[CONTROL],
                "treatment": arms[TREATMENT],
            }
            pairs.append(record)
            with progress_path.open("a", encoding="utf-8") as stream:
                stream.write(json.dumps({"kind": "pair_complete", **record}) + "\n")

    states_summary = []
    for state_index, state in enumerate(states):
        rows = [row for row in pairs if row["state_index"] == state_index]
        if len(rows) != REPETITIONS:
            raise ValueError("incomplete M-406 state repetitions")
        deltas = [row["treatment"]["full_decision_wall_ms"] - row["control"]["full_decision_wall_ms"] for row in rows]
        states_summary.append({
            "state_index": state_index,
            "seed": state["seed"],
            "game_index": state["game_index"],
            "current_turn_index": state["current_turn_index"],
            "paired_time_deltas_ms": deltas,
            "median_time_delta_ms": statistics.median(deltas),
            "control_posterior_median_ms": statistics.median(row["control"]["posterior_ms"] for row in rows),
            "treatment_posterior_median_ms": statistics.median(row["treatment"]["posterior_ms"] for row in rows),
            "treatment_complete_updates": sum(row["treatment"]["posterior_updates"] for row in rows),
            "treatment_budget_fallbacks": sum(row["treatment"]["posterior_fallbacks"] for row in rows),
            "control_cap_hits": sum(row["control"]["cap_hit"] for row in rows),
            "treatment_cap_hits": sum(row["treatment"]["cap_hit"] for row in rows),
            "control_deadline_overruns": sum(row["control"]["decision_deadline_overrun_ms"] > 0 for row in rows),
            "treatment_deadline_overruns": sum(row["treatment"]["decision_deadline_overrun_ms"] > 0 for row in rows),
        })
    state_deltas = [row["median_time_delta_ms"] for row in states_summary]
    report = {
        "schema_version": 1,
        "experiment_id": "M-406",
        "status": "COMPLETE_NATIVE_BUDGETED_POSTERIOR_DIAGNOSTIC",
        "interpretation_limit": "Development-state timing/validity only; no strength inference.",
        "trace_sha256": sha256(trace_path),
        "audit_sha256": sha256(audit_path),
        "selected_states": len(states),
        "repetitions_per_state": REPETITIONS,
        "complete_pairs": len(pairs),
        "warmups": 2,
        "treatment_budget_seconds": 0.5,
        "treatment_batch_size": 64,
        "treatment_complete_updates": sum(row["treatment"]["posterior_updates"] for row in pairs),
        "treatment_budget_fallbacks": sum(row["treatment"]["posterior_fallbacks"] for row in pairs),
        "primary_mean_state_median_time_delta_ms": statistics.fmean(state_deltas),
        "primary_median_state_median_time_delta_ms": statistics.median(state_deltas),
        "primary_state_bootstrap_95_ms": _bootstrap_state_mean(state_deltas),
        "state_results": states_summary,
        "pairs": pairs,
        "elapsed_seconds": time.perf_counter() - started,
    }
    output_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report


def main() -> int:
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trace", type=Path, required=True)
    parser.add_argument("--audit", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    report = run(args.trace, args.audit, args.output)
    print(json.dumps({key: value for key, value in report.items() if key not in ("pairs", "state_results")}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
