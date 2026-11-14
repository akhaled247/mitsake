"""M-478: paired posterior decision and common-rack regret diagnostic."""

from __future__ import annotations

import argparse
import hashlib
import json
import random
import sys
import time
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.agents import (  # noqa: E402
    SearchAgent,
    diagnostic_shared_trial_racks,
    evaluate_candidates_on_racks,
)
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.native_bridge import native_rank_search_candidates  # noqa: E402
from scrabble_engine.opponent_belief import update_rack_posterior  # noqa: E402
from scrabble_engine.search_sampling import stable_candidate_id  # noqa: E402
from scrabble_engine.tiles import Tile  # noqa: E402
from scripts.m310_candidate_audit import _with_zero_streaks  # noqa: E402
from scripts.m312_posterior_phase_audit import _prior_move, _view  # noqa: E402

TRACE = REPO / "ai-vault-scrabble/AI_Vault/experiments/M-476-panel/M-476_control.jsonl"
AUDIT = REPO / "ai-vault-scrabble/AI_Vault/experiments/M-476_control_M310_audit.json"
TRACE_SHA256 = "b2f47c3241653ba7e610fc792d489a0f86046091ea508e419b336880795f5fab"
AUDIT_SHA256 = "96d64c49e1c7b22ddfaadca52fbcb27b44fc0c9b52c45c62b4c2eb51f493055f"
REPETITIONS = 5
WARMUP_REPETITION = -1
EVALUATION_RACKS = 256
WHOLE_CAP_SECONDS = 900.0
CONTROL = "uniform"
TREATMENT = "observed_play_softmax_native_budgeted_posterior"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def seed_for(state: dict, repetition: int, purpose: str) -> int:
    payload = (
        f"M478:{state['seed']}:{state['game_index']}:{state['current_turn_index']}:{repetition}:{purpose}"
    ).encode("ascii")
    return int.from_bytes(hashlib.sha256(payload).digest()[:8], "little")


def select_states(trace_path: Path, audit_path: Path, lexicon):
    if sha256(trace_path) != TRACE_SHA256 or sha256(audit_path) != AUDIT_SHA256:
        raise ValueError("M-478 frozen trace/audit checksum mismatch")
    audit = json.loads(audit_path.read_text(encoding="utf-8"))
    if (
        audit.get("scheduled_games_with_search_turns") != 5
        or audit.get("selected_positions") != 20
        or audit.get("candidate_pool_coverage") != 20
    ):
        raise ValueError("frozen M310 control audit does not match its registered cohort")
    grouped: dict[tuple[int, int], list[dict]] = defaultdict(list)
    with trace_path.open(encoding="utf-8") as stream:
        for line in stream:
            if line.strip():
                row = json.loads(line)
                if row.get("experiment_id") != "M-476-control":
                    raise ValueError("M476 control trace identity mismatch")
                grouped[(int(row["seed"]), int(row["game_index"]))].append(row)
    selected = []
    for (seed, game_index), raw_rows in sorted(grouped.items()):
        rows = _with_zero_streaks(sorted(raw_rows, key=lambda item: int(item["turn_index"])))
        for index in range(2, len(rows)):
            previous_row, reply_row, current_row = rows[index - 2:index + 1]
            if not (
                previous_row.get("agent_id") == "search"
                and reply_row.get("agent_id") == "macondo-simming"
                and reply_row.get("move_kind") == "play"
                and current_row.get("agent_id") == "search"
            ):
                continue
            previous_view = _view(previous_row, lexicon)
            previous_move = _prior_move(previous_row, previous_view, lexicon)
            current_view = _view(current_row, lexicon)
            candidates = native_rank_search_candidates(
                current_view, candidates=12, candidate_pool="equity_score_union"
            )
            if not candidates:
                raise ValueError("eligible state has an empty root candidate pool")
            selected.append({
                "seed": seed,
                "game_index": game_index,
                "reply_turn_index": int(reply_row["turn_index"]),
                "current_turn_index": int(current_row["turn_index"]),
                "previous_view": previous_view,
                "previous_move": previous_move,
                "current_view": current_view,
                "candidate_ids": [stable_candidate_id(move) for move in candidates],
                "candidate_count": len(candidates),
                "candidates": candidates,
            })
            break
    if len(selected) != 5 or len({(row["seed"], row["game_index"]) for row in selected}) != 5:
        raise ValueError(f"expected five earliest eligible game transitions, found {len(selected)}")
    return selected


def _holdout_racks(state: dict, repetition: int) -> dict[str, list[list[Tile]]]:
    view = state["current_view"]
    posterior = update_rack_posterior(
        state["previous_view"], state["previous_move"], view,
        rng=random.Random(seed_for(state, -1, "posterior-reference")),
        particle_budget=64,
        temperature=3.0,
        normalized_softmax=True,
        batch_normalized_softmax=True,
    )
    if not posterior.updated or not posterior.particles:
        raise RuntimeError(f"full-64 reference posterior failed: {posterior.fallback_reason}")
    rack_items = [
        ([Tile("?", True) if token == "?" else Tile(token) for token in rack], weight)
        for rack, weight in posterior.particles
    ]
    rng = random.Random(seed_for(state, -1, "posterior-holdout-racks"))
    posterior_racks = rng.choices(
        [rack for rack, _ in rack_items],
        weights=[weight for _, weight in rack_items],
        k=EVALUATION_RACKS,
    )
    uniform_racks = diagnostic_shared_trial_racks(
        dict(view.unseen), view.opponent_rack_size, EVALUATION_RACKS,
        seed_for(state, -1, "uniform-holdout-racks"),
    )
    for rack_set in (posterior_racks, uniform_racks):
        for rack in rack_set:
            if len(rack) != view.opponent_rack_size:
                raise AssertionError("holdout rack has wrong size")
    return {"posterior": posterior_racks, "uniform": uniform_racks}


def _evaluate(state: dict, values_by_model: dict[str, list[float]], move_id: int) -> dict:
    ids = state["candidate_ids"]
    if move_id not in ids:
        return {"valid": False, "invalid_reason": "selected_move_absent_from_frozen_candidate_pool"}
    output = {}
    for reference, values in values_by_model.items():
        selected_value = values[ids.index(move_id)]
        best_value = max(values)
        output[reference] = {
            "valid": True,
            "selected_value": selected_value,
            "best_value": best_value,
            "regret": best_value - selected_value,
            "oracle_candidate_id": ids[values.index(best_value)],
        }
    return output


def _run_arm(state: dict, model: str, seed: int) -> dict:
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
    if model != CONTROL:
        agent._belief_previous_view = state["previous_view"]
        agent._belief_previous_move = state["previous_move"]
    started = time.perf_counter()
    move = agent.choose(state["current_view"])
    stats = agent.last_stats
    if stats is None:
        raise RuntimeError("SearchAgent returned without stats")
    return {
        "model": model,
        "move_id": stable_candidate_id(move),
        "move_kind": move.kind,
        "decision_wall_ms": (time.perf_counter() - started) * 1000.0,
        "native_search_call_ms": float(stats.native_search_call_ms),
        "posterior_ms": float(stats.posterior_sampling_seconds) * 1000.0,
        "posterior_updates": int(stats.posterior_updates),
        "posterior_fallbacks": int(stats.posterior_fallbacks),
        "posterior_fallback_reason": stats.posterior_fallback_reason,
        "posterior_particles": int(stats.posterior_particles),
        "depth2_trials_full": int(stats.depth2_trials_full),
        "depth2_trials_fallback": int(stats.depth2_trials_fallback_depth1),
        "deadline_overrun_ms": float(stats.decision_deadline_overrun_ms),
    }


def run(trace_path: Path, audit_path: Path, output_path: Path) -> dict:
    progress_path = output_path.with_suffix(output_path.suffix + ".progress.jsonl")
    if output_path.exists() or progress_path.exists():
        raise FileExistsError(f"refusing to overwrite M-478 output/progress: {output_path}")
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    states = select_states(trace_path, audit_path, lexicon)
    started = time.perf_counter()
    evaluations = []
    reference_evaluations = []
    progress_path.parent.mkdir(parents=True, exist_ok=True)
    with progress_path.open("w", encoding="utf-8") as progress:
        progress.write(json.dumps({
            "kind": "manifest", "experiment_id": "M-478",
            "trace_sha256": sha256(trace_path), "audit_sha256": sha256(audit_path),
            "states": [{key: state[key] for key in (
                "seed", "game_index", "reply_turn_index", "current_turn_index",
                "candidate_ids", "candidate_count",
            )} for state in states],
        }) + "\n")
    for state_index, state in enumerate(states):
        if time.perf_counter() - started > WHOLE_CAP_SECONDS:
            raise TimeoutError("M478 exceeded its 900s run cap before state evaluation")
        racks = _holdout_racks(state, 0)
        values_by_model = {}
        for reference, rack_set in racks.items():
            if time.perf_counter() - started > WHOLE_CAP_SECONDS:
                raise TimeoutError("M478 exceeded its 900s run cap during reference evaluation")
            values = evaluate_candidates_on_racks(
                state["current_view"], state["candidates"], rack_set,
                reply_eval="max_score", rollout_utility="legacy",
            )
            values_by_model[reference] = values
            reference_evaluations.append({
                "state_index": state_index,
                "reference": reference,
                "candidate_ids": state["candidate_ids"],
                "candidate_values": values,
                "rack_count": len(rack_set),
            })
            with progress_path.open("a", encoding="utf-8") as stream:
                stream.write(json.dumps({"kind": "reference_complete", **reference_evaluations[-1]}) + "\n")
        # One excluded warmup pair per state.
        warm_seed = seed_for(state, WARMUP_REPETITION, "paired-search")
        _run_arm(state, CONTROL, warm_seed)
        _run_arm(state, TREATMENT, warm_seed)
        for repetition in range(REPETITIONS):
            if time.perf_counter() - started > WHOLE_CAP_SECONDS:
                raise TimeoutError("M478 exceeded its 900s run cap")
            seed = seed_for(state, repetition, "paired-search")
            order = (CONTROL, TREATMENT)
            if (state_index + repetition) % 2:
                order = tuple(reversed(order))
            arms = {model: _run_arm(state, model, seed) for model in order}
            if len(set(state["candidate_ids"])) != len(state["candidate_ids"]):
                raise AssertionError("root candidate IDs are not unique")
            arm_eval = {model: _evaluate(state, values_by_model, result["move_id"])
                        for model, result in arms.items()}
            evaluations.append({
                "state_index": state_index,
                "seed": state["seed"],
                "game_index": state["game_index"],
                "current_turn_index": state["current_turn_index"],
                "repetition": repetition,
                "order": list(order),
                "candidate_count": state["candidate_count"],
                "candidate_ids": state["candidate_ids"],
                "control": arms[CONTROL],
                "treatment": arms[TREATMENT],
                "control_evaluation": arm_eval[CONTROL],
                "treatment_evaluation": arm_eval[TREATMENT],
                "posterior_regret_delta": (
                    arm_eval[TREATMENT]["posterior"]["regret"]
                    - arm_eval[CONTROL]["posterior"]["regret"]
                ) if all(arm_eval[model]["posterior"].get("valid") for model in (CONTROL, TREATMENT)) else None,
                "uniform_regret_delta": (
                    arm_eval[TREATMENT]["uniform"]["regret"]
                    - arm_eval[CONTROL]["uniform"]["regret"]
                ) if all(arm_eval[model]["uniform"].get("valid") for model in (CONTROL, TREATMENT)) else None,
                "move_changed": arms[CONTROL]["move_id"] != arms[TREATMENT]["move_id"],
            })
            with progress_path.open("a", encoding="utf-8") as stream:
                stream.write(json.dumps({"kind": "pair_complete", **evaluations[-1]}) + "\n")
    state_rows = []
    for state_index in range(len(states)):
        rows = [row for row in evaluations if row["state_index"] == state_index]
        posterior_deltas = [row["posterior_regret_delta"] for row in rows if row["posterior_regret_delta"] is not None]
        uniform_deltas = [row["uniform_regret_delta"] for row in rows if row["uniform_regret_delta"] is not None]
        if not posterior_deltas:
            state_rows.append({
                "state_index": state_index,
                "seed": states[state_index]["seed"],
                "game_index": states[state_index]["game_index"],
                "current_turn_index": states[state_index]["current_turn_index"],
                "valid_pairs": 0,
                "invalid_pairs": len(rows),
            })
            continue
        state_rows.append({
            "state_index": state_index,
            "seed": states[state_index]["seed"],
            "game_index": states[state_index]["game_index"],
            "current_turn_index": states[state_index]["current_turn_index"],
            "candidate_count": states[state_index]["candidate_count"],
            "valid_pairs": len(posterior_deltas),
            "invalid_pairs": len(rows) - len(posterior_deltas),
            "median_posterior_regret_delta": sorted(posterior_deltas)[len(rows) // 2],
            "median_uniform_regret_delta": sorted(uniform_deltas)[len(rows) // 2],
            "posterior_better_repetitions": sum(value < 0 for value in posterior_deltas),
            "changed_moves": sum(row["move_changed"] for row in rows),
            "treatment_updates": sum(row["treatment"]["posterior_updates"] for row in rows),
            "treatment_fallbacks": sum(row["treatment"]["posterior_fallbacks"] for row in rows),
        })
    state_medians = [row["median_posterior_regret_delta"] for row in state_rows if row.get("median_posterior_regret_delta") is not None]
    if not state_medians:
        raise RuntimeError("no valid paired actions for the registered regret analysis")
    mean_delta = sum(state_medians) / len(state_medians)
    better_states = sum(delta < 0.0 for delta in state_medians)
    outcome = "INCONCLUSIVE_INVALID_COVERAGE" if len(state_medians) != 5 else (
        "DEVELOPMENT_SIGNAL" if better_states >= 3 and mean_delta < 0.0 else (
            "FALSIFIED" if better_states < 2 or mean_delta >= 0.0 else "INCONCLUSIVE"
        )
    )
    report = {
        "schema_version": 1,
        "experiment_id": "M-478",
        "status": "COMPLETE_DEVELOPMENT_DIAGNOSTIC",
        "interpretation_limit": "Reused M476 public states and one-reply reference; no general-strength or promotion inference.",
        "trace_sha256": sha256(trace_path),
        "audit_sha256": sha256(audit_path),
        "states": len(states),
        "repetitions_per_state": REPETITIONS,
        "warmups": len(states) * 2,
        "evaluation_racks_per_reference": EVALUATION_RACKS,
        "primary_mean_state_median_posterior_regret_delta": mean_delta,
        "states_with_lower_treatment_posterior_regret": better_states,
        "hypothesis_outcome": outcome,
        "state_results": state_rows,
        "reference_evaluations": reference_evaluations,
        "pairs": evaluations,
        "elapsed_seconds": time.perf_counter() - started,
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--trace", type=Path, default=TRACE)
    parser.add_argument("--audit", type=Path, default=AUDIT)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = run(args.trace, args.audit, args.output)
    summary = {key: value for key, value in result.items() if key not in ("pairs", "reference_evaluations")}
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
