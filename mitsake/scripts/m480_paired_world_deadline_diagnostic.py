"""M480: measure cap containment for paired posterior rack worlds."""

from __future__ import annotations

import argparse
import json
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.agents import SearchAgent  # noqa: E402
from scrabble_engine.search_sampling import stable_candidate_id  # noqa: E402
from scripts.m478_posterior_decision_value_diagnostic import (  # noqa: E402
    AUDIT,
    TRACE,
    select_states,
    sha256,
)
from scripts.m479_paired_posterior_worlds_diagnostic import (  # noqa: E402
    MODEL,
    WHOLE_CAP_SECONDS,
    seed_for,
)

REPETITIONS = 5
TRACE_SHA256 = "b2f47c3241653ba7e610fc792d489a0f86046091ea508e419b336880795f5fab"
AUDIT_SHA256 = "96d64c49e1c7b22ddfaadca52fbcb27b44fc0c9b52c45c62b4c2eb51f493055f"
M479_RESULT = REPO / "ai-vault-scrabble/AI_Vault/experiments/M-479_paired_posterior_worlds_results.json"


def run_arm(state: dict, seed: int) -> dict:
    agent = SearchAgent(
        seed=seed,
        candidates=12,
        trials=48,
        exact_endgame_tile_threshold=6,
        opponent_rack_model=MODEL,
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
        pair_trial_samples=True,
        reject_score_sacrifice_override=True,
        total_decision_deadline_ms=6000.0,
        search_decision_deadline_reserve_ms=250.0,
    )
    agent._belief_previous_view = state["previous_view"]
    agent._belief_previous_move = state["previous_move"]
    started = time.perf_counter()
    move = agent.choose(state["current_view"])
    stats = agent.last_stats
    if stats is None:
        raise RuntimeError("SearchAgent returned without stats")
    return {
        "move_id": stable_candidate_id(move),
        "move_kind": move.kind,
        "decision_wall_ms": (time.perf_counter() - started) * 1000.0,
        "posterior_ms": float(stats.posterior_sampling_seconds) * 1000.0,
        "posterior_updates": int(stats.posterior_updates),
        "posterior_fallbacks": int(stats.posterior_fallbacks),
        "posterior_fallback_reason": stats.posterior_fallback_reason,
        "posterior_particles": int(stats.posterior_particles),
        "depth2_trials_full": int(stats.depth2_trials_full),
        "depth2_trials_fallback": int(stats.depth2_trials_fallback_depth1),
        "deadline_overrun_ms": float(stats.decision_deadline_overrun_ms),
    }


def run(output_path: Path) -> dict:
    progress = output_path.with_suffix(output_path.suffix + ".progress.jsonl")
    if output_path.exists() or progress.exists():
        raise FileExistsError(f"refusing to overwrite M480 outputs: {output_path}")
    if sha256(TRACE) != TRACE_SHA256 or sha256(AUDIT) != AUDIT_SHA256:
        raise ValueError("M480 frozen M476 input checksum mismatch")
    baseline = json.loads(M479_RESULT.read_text(encoding="utf-8"))
    if baseline.get("experiment_id") != "M-479" or len(baseline.get("pairs", [])) != 25:
        raise ValueError("M480 requires all 25 archived M479 paired observations")
    lexicon = __import__("scrabble_engine.lexicon", fromlist=["default_lexicon_path", "get_cached_lexicon"])
    states = select_states(
        TRACE,
        AUDIT,
        lexicon.get_cached_lexicon(str(lexicon.default_lexicon_path())),
    )
    if len(states) != 5:
        raise ValueError(f"expected 5 frozen states, got {len(states)}")
    started = time.perf_counter()
    rows: list[dict] = []
    with progress.open("w", encoding="utf-8") as stream:
        stream.write(json.dumps({
            "kind": "manifest",
            "experiment_id": "M-480",
            "trace_sha256": sha256(TRACE),
            "audit_sha256": sha256(AUDIT),
            "m479_raw_sha256": sha256(M479_RESULT),
            "states": [{key: state[key] for key in (
                "seed", "game_index", "current_turn_index", "candidate_ids", "candidate_count",
            )} for state in states],
        }) + "\n")

    baseline_by_key = {
        (int(row["state_index"]), int(row["repetition"])): row["paired"]
        for row in baseline["pairs"]
    }
    for state_index, state in enumerate(states):
        if time.perf_counter() - started > WHOLE_CAP_SECONDS:
            raise TimeoutError("M480 exceeded 900s before state")
        warm = run_arm(state, seed_for(state, -1, "paired-search"))
        with progress.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps({"kind": "warmup_complete", "state_index": state_index, "decision": warm}) + "\n")
        for repetition in range(REPETITIONS):
            if time.perf_counter() - started > WHOLE_CAP_SECONDS:
                raise TimeoutError("M480 exceeded 900s between decisions")
            result = run_arm(state, seed_for(state, repetition, "paired-search"))
            candidate_evaluations = result["depth2_trials_full"] + result["depth2_trials_fallback"]
            if candidate_evaluations % state["candidate_count"] != 0:
                raise AssertionError(
                    "paired-world cutoff left uneven candidate coverage: "
                    f"{candidate_evaluations} evaluations / {state['candidate_count']} candidates"
                )
            old = baseline_by_key[(state_index, repetition)]
            row = {
                "kind": "decision_complete",
                "state_index": state_index,
                "repetition": repetition,
                "seed": state["seed"],
                "game_index": state["game_index"],
                "candidate_count": state["candidate_count"],
                "candidate_ids": state["candidate_ids"],
                "candidate_evaluations": candidate_evaluations,
                "complete_shared_worlds": candidate_evaluations // state["candidate_count"],
                "pre_fix": old,
                "treatment": result,
                "treatment_minus_pre_fix_ms": result["decision_wall_ms"] - old["decision_wall_ms"],
                "fallback_delta": result["depth2_trials_fallback"] - old["depth2_trials_fallback"],
                "move_changed": result["move_id"] != old["move_id"],
            }
            rows.append(row)
            with progress.open("a", encoding="utf-8") as stream:
                stream.write(json.dumps(row) + "\n")

    summaries = []
    for state_index in range(len(states)):
        group = [row for row in rows if row["state_index"] == state_index]
        treatment = [row["treatment"] for row in group]
        old = [row["pre_fix"] for row in group]
        summaries.append({
            "state_index": state_index,
            "repetitions": len(group),
            "pre_fix_median_wall_ms": statistics.median(x["decision_wall_ms"] for x in old),
            "treatment_median_wall_ms": statistics.median(x["decision_wall_ms"] for x in treatment),
            "pre_fix_overruns": sum(x["deadline_overrun_ms"] > 0 for x in old),
            "treatment_overruns": sum(x["deadline_overrun_ms"] > 0 for x in treatment),
            "pre_fix_fallback_trials": sum(x["depth2_trials_fallback"] for x in old),
            "treatment_fallback_trials": sum(x["depth2_trials_fallback"] for x in treatment),
            "treatment_max_overrun_ms": max(x["deadline_overrun_ms"] for x in treatment),
            "changed_moves": sum(row["move_changed"] for row in group),
        })
    all_old = [row["pre_fix"] for row in rows]
    all_new = [row["treatment"] for row in rows]
    fallback_reduced = sum(x["depth2_trials_fallback"] for x in all_new) < sum(
        x["depth2_trials_fallback"] for x in all_old
    )
    max_overrun_reduced = max(x["deadline_overrun_ms"] for x in all_new) < max(
        x["deadline_overrun_ms"] for x in all_old
    )
    outcome = "MECHANISM_GATE_PASS" if fallback_reduced and max_overrun_reduced else "MECHANISM_GATE_FAIL"
    result = {
        "schema_version": 1,
        "experiment_id": "M-480",
        "status": "COMPLETE_DEVELOPMENT_TIMING_DIAGNOSTIC",
        "interpretation_limit": "Same reused M476 states and M479 seeds; deadline-mechanism validation only, no CRN value or strength inference.",
        "m479_raw_sha256": sha256(M479_RESULT),
        "states": len(states),
        "measured_repetitions_per_state": REPETITIONS,
        "pre_fix_total_fallback_trials": sum(x["depth2_trials_fallback"] for x in all_old),
        "treatment_total_fallback_trials": sum(x["depth2_trials_fallback"] for x in all_new),
        "pre_fix_overruns": sum(x["deadline_overrun_ms"] > 0 for x in all_old),
        "treatment_overruns": sum(x["deadline_overrun_ms"] > 0 for x in all_new),
        "pre_fix_max_overrun_ms": max(x["deadline_overrun_ms"] for x in all_old),
        "treatment_max_overrun_ms": max(x["deadline_overrun_ms"] for x in all_new),
        "pre_fix_fallback_reduction": fallback_reduced,
        "max_overrun_reduction": max_overrun_reduced,
        "hypothesis_outcome": outcome,
        "state_results": summaries,
        "decisions": rows,
        "elapsed_seconds": time.perf_counter() - started,
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = run(args.output)
    print(json.dumps({key: value for key, value in result.items() if key != "decisions"}, indent=2))


if __name__ == "__main__":
    main()
