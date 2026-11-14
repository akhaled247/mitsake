"""M482: held-out validation of a small posterior decision-leverage pilot."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
import statistics
import sys
import time
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.agents import (  # noqa: E402
    diagnostic_shared_trial_racks,
    evaluate_candidates_on_racks,
)
from scrabble_engine.game import PublicView  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.native_bridge import native_rank_search_candidates  # noqa: E402
from scrabble_engine.opponent_belief import update_rack_posterior  # noqa: E402
from scrabble_engine.search_sampling import stable_candidate_id  # noqa: E402
from scrabble_engine.tiles import Tile  # noqa: E402
from scripts.m310_candidate_audit import _with_zero_streaks  # noqa: E402
from scripts.m312_posterior_phase_audit import _prior_move, _view  # noqa: E402

TRACE_SHA256 = ""
AUDIT_SHA256 = ""
BASE_SEED = 20268178
GAMES = 5
PILOT_RACKS = 8
REFERENCE_RACKS = 256
ANALYSIS_CAP_SECONDS = 7200.0
TEMPERATURE = 3.0
PARTICLES = 64
POSTERIOR_BUDGET_SECONDS = 0.500
REPLY_EVAL = "max_score"
ROLLOUT_UTILITY = "legacy"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _seed(state: dict, purpose: str) -> int:
    data = f"M482:{state['seed']}:{state['game_index']}:{state['turn_index']}:{purpose}".encode("ascii")
    return int.from_bytes(hashlib.sha256(data).digest()[:8], "little")


def _spearman(xs: list[float], ys: list[float]) -> float | None:
    if len(xs) != len(ys) or len(xs) < 3:
        return None

    def ranks(values: list[float]) -> list[float]:
        order = sorted(range(len(values)), key=lambda index: values[index])
        output = [0.0] * len(values)
        start = 0
        while start < len(order):
            end = start + 1
            while end < len(order) and values[order[end]] == values[order[start]]:
                end += 1
            rank = (start + end - 1) / 2.0
            for offset in range(start, end):
                output[order[offset]] = rank
            start = end
        return output

    rx, ry = ranks(xs), ranks(ys)
    mx, my = statistics.mean(rx), statistics.mean(ry)
    vx = sum((value - mx) ** 2 for value in rx)
    vy = sum((value - my) ** 2 for value in ry)
    if vx == 0.0 or vy == 0.0:
        return None
    return sum((x - mx) * (y - my) for x, y in zip(rx, ry)) / math.sqrt(vx * vy)


def _states(trace: Path, audit_path: Path, lexicon) -> list[dict]:
    audit = json.loads(audit_path.read_text(encoding="utf-8"))
    if audit.get("scheduled_games_with_search_turns") != GAMES:
        raise ValueError("M310 audit game count does not match the frozen five-game block")
    if audit.get("selected_positions") != GAMES * 4:
        raise ValueError("M310 did not select exactly one position in each frozen bag bin/game")
    if audit.get("candidate_pool_coverage") != GAMES * 4:
        raise ValueError("M310 candidate-pool coverage is incomplete")
    for row in audit["positions"]:
        if not row.get("rust_python_order_match") or not row.get("actual_transition_verified"):
            raise ValueError("M310 public legality/candidate parity check failed")

    selected = {
        (int(row["seed"]), int(row["game_index"]), int(row["turn_index"])): row
        for row in audit["positions"]
    }
    grouped: dict[tuple[int, int], list[dict]] = defaultdict(list)
    with trace.open("r", encoding="utf-8") as stream:
        for line in stream:
            if line.strip():
                row = json.loads(line)
                if row.get("experiment_id") != "M-482-control":
                    raise ValueError("M482 trace identity mismatch")
                grouped[(int(row["seed"]), int(row["game_index"]))].append(row)

    output = []
    for group, rows in sorted(grouped.items()):
        rows.sort(key=lambda row: int(row["turn_index"]))
        search_rows = [row for row in _with_zero_streaks(rows) if row.get("agent_id") == "search"]
        previous_row = None
        for current_row in search_rows:
            key = (int(current_row["seed"]), int(current_row["game_index"]), int(current_row["turn_index"]))
            if key in selected:
                item = selected[key]
                state = {
                    "seed": key[0],
                    "game_index": key[1],
                    "turn_index": key[2],
                    "bag_bin": item["bag_bin"],
                    "bag_count": int(current_row["bag_count_before"]),
                    "current_view": _view(current_row, lexicon),
                    "previous_view": None,
                    "previous_move": None,
                }
                if previous_row is not None:
                    state["previous_view"] = _view(previous_row, lexicon)
                    state["previous_move"] = _prior_move(previous_row, state["previous_view"], lexicon)
                output.append(state)
            previous_row = current_row
    output.sort(key=lambda state: (state["seed"], state["game_index"], state["turn_index"]))
    return output


def _posterior(state: dict) -> dict:
    view: PublicView = state["current_view"]
    if state["previous_view"] is None or state["previous_move"] is None:
        return {"updated": False, "fallback_reason": "no_previous_action", "particles": [], "ess": None, "wall_ms": 0.0}
    started = time.perf_counter()
    posterior = update_rack_posterior(
        state["previous_view"],
        state["previous_move"],
        view,
        rng=random.Random(_seed(state, "posterior")),
        particle_budget=PARTICLES,
        temperature=TEMPERATURE,
        normalized_softmax=True,
        batch_normalized_softmax=True,
        max_inference_seconds=POSTERIOR_BUDGET_SECONDS,
        inference_batch_size=64,
        deadline_aware_batch=True,
    )
    return {
        "updated": bool(posterior.updated),
        "fallback_reason": posterior.fallback_reason,
        "particles": list(posterior.particles),
        "ess": float(posterior.effective_sample_size),
        "particle_count": int(posterior.particle_count),
        "wall_ms": (time.perf_counter() - started) * 1000.0,
    }


def _rack_set(state: dict, posterior: dict, purpose: str, count: int, use_posterior: bool) -> list[list[Tile]]:
    view: PublicView = state["current_view"]
    seed = _seed(state, purpose)
    if use_posterior and posterior["updated"]:
        items = [
            ([Tile("?", True) if token == "?" else Tile(token) for token in rack], weight)
            for rack, weight in posterior["particles"]
        ]
        rng = random.Random(seed)
        return rng.choices([rack for rack, _ in items], weights=[weight for _, weight in items], k=count)
    return diagnostic_shared_trial_racks(dict(view.unseen), view.opponent_rack_size, count, seed)


def _leverage(state: dict, racks: dict[str, list[list[Tile]]]) -> dict:
    view: PublicView = state["current_view"]
    candidates = state["candidates"]
    started = time.perf_counter()
    posterior_values = evaluate_candidates_on_racks(
        view, candidates, racks["posterior"], reply_eval=REPLY_EVAL, rollout_utility=ROLLOUT_UTILITY
    )
    uniform_values = evaluate_candidates_on_racks(
        view, candidates, racks["uniform"], reply_eval=REPLY_EVAL, rollout_utility=ROLLOUT_UTILITY
    )
    elapsed = (time.perf_counter() - started) * 1000.0
    posterior_choice = max(range(len(candidates)), key=posterior_values.__getitem__)
    uniform_choice = max(range(len(candidates)), key=uniform_values.__getitem__)
    regret = max(posterior_values) - posterior_values[uniform_choice]
    return {
        "leverage": float(regret),
        "posterior_choice_id": stable_candidate_id(candidates[posterior_choice]),
        "uniform_choice_id": stable_candidate_id(candidates[uniform_choice]),
        "choice_changed": posterior_choice != uniform_choice,
        "posterior_values": posterior_values,
        "uniform_values": uniform_values,
        "evaluation_wall_ms": elapsed,
    }


def _cross_validate(rows: list[dict]) -> dict:
    eligible = [row for row in rows if row.get("pilot_leverage") is not None and row.get("reference_leverage") is not None]
    groups = sorted({(row["seed"], row["game_index"]) for row in eligible})
    predictions = []
    fold_summaries = []
    for group in groups:
        train = [row for row in eligible if (row["seed"], row["game_index"]) != group]
        test = [row for row in eligible if (row["seed"], row["game_index"]) == group]
        if len(train) < 3 or not test:
            continue
        xs = [float(row["pilot_leverage"]) for row in train]
        ys = [float(row["reference_leverage"]) for row in train]
        mean_x, mean_y = statistics.mean(xs), statistics.mean(ys)
        var_x = sum((x - mean_x) ** 2 for x in xs)
        slope = sum((x - mean_x) * (y - mean_y) for x, y in zip(xs, ys)) / var_x if var_x else 0.0
        intercept = mean_y - slope * mean_x
        fold = []
        for row in test:
            prediction = intercept + slope * float(row["pilot_leverage"])
            baseline = mean_y
            item = {
                "seed": row["seed"],
                "game_index": row["game_index"],
                "turn_index": row["turn_index"],
                "pilot_leverage": row["pilot_leverage"],
                "reference_leverage": row["reference_leverage"],
                "prediction": prediction,
                "training_mean_prediction": baseline,
            }
            predictions.append(item)
            fold.append(item)
        fold_summaries.append({
            "seed": group[0],
            "game_index": group[1],
            "training_states": len(train),
            "heldout_states": len(test),
            "training_slope": slope,
            "training_intercept": intercept,
            "heldout_pilot_sse": sum((x["prediction"] - x["reference_leverage"]) ** 2 for x in fold),
            "heldout_baseline_sse": sum((x["training_mean_prediction"] - x["reference_leverage"]) ** 2 for x in fold),
        })
    if not predictions:
        return {"heldout_states": 0, "folds": fold_summaries, "predictions": predictions}
    pilot_sse = sum((x["prediction"] - x["reference_leverage"]) ** 2 for x in predictions)
    baseline_sse = sum((x["training_mean_prediction"] - x["reference_leverage"]) ** 2 for x in predictions)
    rmse = math.sqrt(pilot_sse / len(predictions))
    baseline_rmse = math.sqrt(baseline_sse / len(predictions))
    skill = 1.0 - rmse / baseline_rmse if baseline_rmse else 0.0
    rho = _spearman([x["prediction"] for x in predictions], [x["reference_leverage"] for x in predictions])
    fold_wins = sum(x["heldout_pilot_sse"] < x["heldout_baseline_sse"] for x in fold_summaries)
    return {
        "heldout_states": len(predictions),
        "folds": fold_summaries,
        "predictions": predictions,
        "pilot_rmse": rmse,
        "training_mean_rmse": baseline_rmse,
        "rmse_skill": skill,
        "spearman_prediction_vs_reference": rho,
        "folds_beating_baseline": fold_wins,
    }


def run(trace_path: Path, audit_path: Path, output_path: Path) -> dict:
    if output_path.exists():
        raise FileExistsError(f"refusing to overwrite M482 result: {output_path}")
    if TRACE_SHA256 and sha256(trace_path) != TRACE_SHA256:
        raise ValueError("M482 trace checksum mismatch")
    if AUDIT_SHA256 and sha256(audit_path) != AUDIT_SHA256:
        raise ValueError("M482 audit checksum mismatch")
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    audit_doc = json.loads(audit_path.read_text(encoding="utf-8"))
    states = _states(trace_path, audit_path, lexicon)
    audit_by_key = {
        (int(item["seed"]), int(item["game_index"]), int(item["turn_index"])): item
        for item in audit_doc["positions"]
    }
    started = time.perf_counter()
    output: list[dict] = []
    progress_path = output_path.with_suffix(output_path.suffix + ".progress.jsonl")
    if progress_path.exists():
        raise FileExistsError(f"refusing to overwrite M482 progress: {progress_path}")
    progress_path.parent.mkdir(parents=True, exist_ok=True)
    with progress_path.open("w", encoding="utf-8") as stream:
        stream.write(json.dumps({
            "kind": "manifest",
            "trace_sha256": sha256(trace_path),
            "audit_sha256": sha256(audit_path),
            "states": len(states),
        }) + "\n")

    for state_index, state in enumerate(states):
        if time.perf_counter() - started >= ANALYSIS_CAP_SECONDS:
            raise TimeoutError("M482 offline analysis exceeded its 7,200s cap; see progress journal")
        posterior = _posterior(state)
        candidates = native_rank_search_candidates(
            state["current_view"], candidates=12, candidate_pool="equity_score_union"
        )[:12]
        audit_row = audit_by_key[(state["seed"], state["game_index"], state["turn_index"])]
        if len(candidates) != int(audit_row["candidate_count"]):
            raise ValueError("M482 candidate count diverges from its M310 public audit")
        state["candidates"] = candidates
        state["candidate_ids"] = [stable_candidate_id(move) for move in candidates]
        state["candidate_count"] = len(candidates)
        posterior_racks_pilot = _rack_set(state, posterior, "pilot-posterior", PILOT_RACKS, True)
        uniform_racks_pilot = _rack_set(state, posterior, "pilot-uniform", PILOT_RACKS, False)
        posterior_racks_reference = _rack_set(state, posterior, "reference-posterior", REFERENCE_RACKS, True)
        uniform_racks_reference = _rack_set(state, posterior, "reference-uniform", REFERENCE_RACKS, False)
        pilot = _leverage(state, {"posterior": posterior_racks_pilot, "uniform": uniform_racks_pilot})
        reference = _leverage(state, {"posterior": posterior_racks_reference, "uniform": uniform_racks_reference})
        row = {
            "state_index": state_index,
            "seed": state["seed"],
            "game_index": state["game_index"],
            "turn_index": state["turn_index"],
            "bag_bin": state["bag_bin"],
            "bag_count": state["bag_count"],
            "candidate_ids": state["candidate_ids"],
            "candidate_count": state["candidate_count"],
            "posterior_updated": posterior["updated"],
            "posterior_fallback_reason": posterior["fallback_reason"],
            "posterior_particle_count": posterior.get("particle_count", 0),
            "posterior_ess": posterior["ess"],
            "posterior_wall_ms": posterior["wall_ms"],
            "pilot_leverage": pilot["leverage"],
            "pilot_choice_changed": pilot["choice_changed"],
            "pilot_evaluation_wall_ms": pilot["evaluation_wall_ms"],
            "pilot_posterior_choice_id": pilot["posterior_choice_id"],
            "pilot_uniform_choice_id": pilot["uniform_choice_id"],
            "reference_leverage": reference["leverage"],
            "reference_choice_changed": reference["choice_changed"],
            "reference_evaluation_wall_ms": reference["evaluation_wall_ms"],
            "reference_posterior_choice_id": reference["posterior_choice_id"],
            "reference_uniform_choice_id": reference["uniform_choice_id"],
        }
        output.append(row)
        with progress_path.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps({"kind": "state_complete", **row}) + "\n")

    eligible_count = sum(row["posterior_updated"] for row in output)
    groups = len({(row["seed"], row["game_index"]) for row in output if row["posterior_updated"]})
    cv = _cross_validate(output) if eligible_count >= 12 and groups >= 4 else {
        "heldout_states": 0, "folds": [], "predictions": [],
    }
    pilot_times = [row["pilot_evaluation_wall_ms"] for row in output if row["posterior_updated"]]
    pilot_median = statistics.median(pilot_times) if pilot_times else None
    pilot_p90 = sorted(pilot_times)[min(len(pilot_times) - 1, math.ceil(0.9 * len(pilot_times)) - 1)] if pilot_times else None
    valid = eligible_count >= 12 and groups >= 4
    pass_gate = bool(
        valid
        and pilot_median is not None and pilot_median < 250.0
        and pilot_p90 is not None and pilot_p90 < 500.0
        and cv.get("rmse_skill", -1.0) >= 0.20
        and cv.get("spearman_prediction_vs_reference") is not None
        and cv["spearman_prediction_vs_reference"] >= 0.40
    )
    result = {
        "schema_version": 1,
        "experiment_id": "M-482",
        "status": "COMPLETE_DEVELOPMENT_SCREEN",
        "interpretation_limit": "Five fresh game groups; one-reply model-conditional leverage only; no strength claim.",
        "trace_sha256": sha256(trace_path),
        "audit_sha256": sha256(audit_path),
        "selected_states": len(output),
        "posterior_updated_states": eligible_count,
        "eligible_game_groups": groups,
        "pilot_racks_per_model": PILOT_RACKS,
        "reference_racks_per_model": REFERENCE_RACKS,
        "pilot_runtime_median_ms": pilot_median,
        "pilot_runtime_p90_ms": pilot_p90,
        "cross_validation": cv,
        "data_and_correctness_gate_pass": valid,
        "runtime_gate_pass": bool(pilot_median is not None and pilot_median < 250.0 and pilot_p90 is not None and pilot_p90 < 500.0),
        "prediction_gate_pass": bool(cv.get("rmse_skill", -1.0) >= 0.20 and (cv.get("spearman_prediction_vs_reference") or -1.0) >= 0.40),
        "hypothesis_outcome": "SCREEN_SIGNAL" if pass_gate else "SCREEN_GATE_FAIL_OR_INFEASIBLE",
        "states": output,
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--trace", type=Path, required=True)
    parser.add_argument("--audit", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = run(args.trace, args.audit, args.output)
    print(json.dumps({key: value for key, value in result.items() if key not in ("states", "cross_validation")}, indent=2))


if __name__ == "__main__":
    main()
