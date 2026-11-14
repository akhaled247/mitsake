"""M-479: paired versus independent posterior worlds in depth-2 search."""

from __future__ import annotations

import argparse
import hashlib
import json
import random
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.agents import SearchAgent, evaluate_candidates_on_racks  # noqa: E402
from scrabble_engine.search_sampling import stable_candidate_id  # noqa: E402
from scripts.m478_posterior_decision_value_diagnostic import (  # noqa: E402
    AUDIT,
    EVALUATION_RACKS,
    TRACE,
    _evaluate,
    _holdout_racks,
    select_states,
    sha256,
)

REPETITIONS = 5
WHOLE_CAP_SECONDS = 900.0
MODEL = "observed_play_softmax_native_budgeted_posterior"
INDEPENDENT = "independent_posterior_worlds"
PAIRED = "paired_posterior_worlds"
TRACE_SHA256 = "b2f47c3241653ba7e610fc792d489a0f86046091ea508e419b336880795f5fab"
AUDIT_SHA256 = "96d64c49e1c7b22ddfaadca52fbcb27b44fc0c9b52c45c62b4c2eb51f493055f"


def seed_for(state: dict, repetition: int, purpose: str) -> int:
    payload = (
        f"M479:{state['seed']}:{state['game_index']}:{state['current_turn_index']}:{repetition}:{purpose}"
    ).encode("ascii")
    return int.from_bytes(hashlib.sha256(payload).digest()[:8], "little")


def _run_arm(state: dict, paired: bool, seed: int) -> dict:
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
        pair_trial_samples=paired,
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
        "paired_worlds": paired,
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


def run(output_path: Path, trace_path: Path = TRACE, audit_path: Path = AUDIT) -> dict:
    progress_path = output_path.with_suffix(output_path.suffix + ".progress.jsonl")
    if output_path.exists() or progress_path.exists():
        raise FileExistsError(f"refusing to overwrite M479 output/progress: {output_path}")
    if sha256(trace_path) != TRACE_SHA256 or sha256(audit_path) != AUDIT_SHA256:
        raise ValueError("M479 frozen M476 input checksum mismatch")
    lexicon = __import__("scrabble_engine.lexicon", fromlist=["default_lexicon_path", "get_cached_lexicon"])
    states = select_states(
        trace_path,
        audit_path,
        lexicon.get_cached_lexicon(str(lexicon.default_lexicon_path())),
    )
    started = time.perf_counter()
    pairs = []
    references = []
    progress_path.parent.mkdir(parents=True, exist_ok=True)
    with progress_path.open("w", encoding="utf-8") as stream:
        stream.write(json.dumps({
            "kind": "manifest", "experiment_id": "M-479",
            "trace_sha256": sha256(trace_path), "audit_sha256": sha256(audit_path),
            "states": [{key: state[key] for key in (
                "seed", "game_index", "reply_turn_index", "current_turn_index",
                "candidate_ids", "candidate_count",
            )} for state in states],
        }) + "\n")
    for state_index, state in enumerate(states):
        if time.perf_counter() - started > WHOLE_CAP_SECONDS:
            raise TimeoutError("M479 exceeded its 900s cap before state evaluation")
        racks = _holdout_racks(state, 0)
        values = {}
        for reference, rack_set in racks.items():
            if time.perf_counter() - started > WHOLE_CAP_SECONDS:
                raise TimeoutError("M479 exceeded its 900s cap during reference evaluation")
            candidate_values = evaluate_candidates_on_racks(
                state["current_view"], state["candidates"], rack_set,
                reply_eval="max_score", rollout_utility="legacy",
            )
            values[reference] = candidate_values
            row = {
                "state_index": state_index,
                "reference": reference,
                "candidate_ids": state["candidate_ids"],
                "candidate_values": candidate_values,
                "rack_count": len(rack_set),
            }
            references.append(row)
            with progress_path.open("a", encoding="utf-8") as stream:
                stream.write(json.dumps({"kind": "reference_complete", **row}) + "\n")

        warm_seed = seed_for(state, -1, "paired-search")
        _run_arm(state, False, warm_seed)
        _run_arm(state, True, warm_seed)
        for repetition in range(REPETITIONS):
            if time.perf_counter() - started > WHOLE_CAP_SECONDS:
                raise TimeoutError("M479 exceeded its 900s cap between measured pairs")
            seed = seed_for(state, repetition, "paired-search")
            order = (INDEPENDENT, PAIRED)
            if (state_index + repetition) % 2:
                order = tuple(reversed(order))
            arms = {
                label: _run_arm(state, label == PAIRED, seed)
                for label in order
            }
            independent_eval = _evaluate(state, values, arms[INDEPENDENT]["move_id"])
            paired_eval = _evaluate(state, values, arms[PAIRED]["move_id"])
            regret_delta = (
                paired_eval["posterior"]["regret"] - independent_eval["posterior"]["regret"]
                if independent_eval["posterior"].get("valid") and paired_eval["posterior"].get("valid")
                else None
            )
            uniform_delta = (
                paired_eval["uniform"]["regret"] - independent_eval["uniform"]["regret"]
                if independent_eval["uniform"].get("valid") and paired_eval["uniform"].get("valid")
                else None
            )
            pair = {
                "state_index": state_index,
                "seed": state["seed"],
                "game_index": state["game_index"],
                "current_turn_index": state["current_turn_index"],
                "repetition": repetition,
                "order": list(order),
                "candidate_count": state["candidate_count"],
                "candidate_ids": state["candidate_ids"],
                "independent": arms[INDEPENDENT],
                "paired": arms[PAIRED],
                "independent_evaluation": independent_eval,
                "paired_evaluation": paired_eval,
                "posterior_regret_delta": regret_delta,
                "uniform_regret_delta": uniform_delta,
                "move_changed": arms[INDEPENDENT]["move_id"] != arms[PAIRED]["move_id"],
            }
            pairs.append(pair)
            with progress_path.open("a", encoding="utf-8") as stream:
                stream.write(json.dumps({"kind": "pair_complete", **pair}) + "\n")

    state_results = []
    for state_index, state in enumerate(states):
        rows = [row for row in pairs if row["state_index"] == state_index]
        deltas = [row["posterior_regret_delta"] for row in rows if row["posterior_regret_delta"] is not None]
        if not deltas:
            state_results.append({"state_index": state_index, "valid_pairs": 0})
            continue
        state_results.append({
            "state_index": state_index,
            "seed": state["seed"],
            "game_index": state["game_index"],
            "current_turn_index": state["current_turn_index"],
            "valid_pairs": len(deltas),
            "invalid_pairs": len(rows) - len(deltas),
            "median_posterior_regret_delta": sorted(deltas)[len(deltas) // 2],
            "median_uniform_regret_delta": sorted(
                row["uniform_regret_delta"] for row in rows if row["uniform_regret_delta"] is not None
            )[len(deltas) // 2] if deltas else None,
            "posterior_better_repetitions": sum(value < 0.0 for value in deltas),
            "changed_moves": sum(row["move_changed"] for row in rows),
            "paired_updates": sum(row["paired"]["posterior_updates"] for row in rows),
            "paired_fallbacks": sum(row["paired"]["posterior_fallbacks"] for row in rows),
        })
    medians = [row["median_posterior_regret_delta"] for row in state_results if row.get("median_posterior_regret_delta") is not None]
    if len(medians) != len(states):
        outcome = "INCONCLUSIVE_INVALID_COVERAGE"
        mean_delta = None
        better_states = sum(value < 0 for value in medians)
    else:
        mean_delta = sum(medians) / len(medians)
        better_states = sum(value < 0.0 for value in medians)
        outcome = "DEVELOPMENT_SIGNAL" if better_states >= 3 and mean_delta < 0.0 else (
            "FALSIFIED" if better_states < 2 or mean_delta >= 0.0 else "INCONCLUSIVE"
        )
    result = {
        "schema_version": 1,
        "experiment_id": "M-479",
        "status": "COMPLETE_DEVELOPMENT_DIAGNOSTIC",
        "interpretation_limit": "Reused M476 states and one-reply reference; no strength or promotion inference.",
        "trace_sha256": sha256(trace_path),
        "audit_sha256": sha256(audit_path),
        "states": len(states),
        "measured_repetitions_per_state": REPETITIONS,
        "warmups": len(states) * 2,
        "evaluation_racks_per_reference": EVALUATION_RACKS,
        "primary_mean_state_median_posterior_regret_delta": mean_delta,
        "states_with_lower_paired_posterior_regret": better_states,
        "hypothesis_outcome": outcome,
        "state_results": state_results,
        "reference_evaluations": references,
        "pairs": pairs,
        "elapsed_seconds": time.perf_counter() - started,
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--trace", type=Path, default=TRACE)
    parser.add_argument("--audit", type=Path, default=AUDIT)
    args = parser.parse_args()
    result = run(args.output, args.trace, args.audit)
    print(json.dumps({key: value for key, value in result.items() if key not in ("pairs", "reference_evaluations")}, indent=2))


if __name__ == "__main__":
    main()
