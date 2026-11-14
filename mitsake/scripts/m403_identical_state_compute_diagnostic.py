"""M-403: paired full-decision compute on identical M-402 public states."""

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

from scrabble_engine.agents import SearchAgent  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.native_bridge import native_rank_search_candidates  # noqa: E402
from scrabble_engine.search_sampling import stable_candidate_id  # noqa: E402
from scripts.m310_candidate_audit import _with_zero_streaks  # noqa: E402
from scripts.m312_posterior_phase_audit import _prior_move, _view  # noqa: E402

EXPERIMENT_ID = "M-403"
REPETITIONS = 5
WHOLE_CAP_SECONDS = 600.0


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _seed(seed: int, game_index: int, turn_index: int, repetition: int) -> int:
    payload = f"M403:{seed}:{game_index}:{turn_index}:{repetition}".encode("ascii")
    return int.from_bytes(hashlib.sha256(payload).digest()[:8], "little")


def select_states(trace_path: Path, audit_path: Path, lexicon):
    audit = json.loads(audit_path.read_text(encoding="utf-8"))
    if audit.get("experiment_id") != "M-402-control-screen" or not audit.get("integrity_pass"):
        raise ValueError("M-310 M-402 control audit failed or mismatched")
    summary = audit.get("summary", {})
    if (
        summary.get("scheduled_games") != 5
        or summary.get("completed_valid_games") != 5
        or summary.get("excluded_games")
        or summary.get("privacy_violations")
    ):
        raise ValueError("M-310 control integrity summary is not the frozen 5/5 cohort")

    games: dict[tuple[int, int], list[dict]] = defaultdict(list)
    with trace_path.open(encoding="utf-8") as stream:
        for line in stream:
            if line.strip():
                row = json.loads(line)
                if row.get("experiment_id") != "M-402-control-screen":
                    raise ValueError("control trace experiment identity mismatch")
                games[(int(row["seed"]), int(row["game_index"]))].append(row)

    selected = []
    for (seed, game_index), raw_rows in sorted(games.items()):
        rows = _with_zero_streaks(sorted(raw_rows, key=lambda row: int(row["turn_index"])))
        for index in range(2, len(rows)):
            previous_row, reply_row, current_row = rows[index - 2 : index + 1]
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
            # Preflight the exact Rust ranking used by the timed native search;
            # `equity_score_union` can return more than the requested 12 moves.
            root_moves = native_rank_search_candidates(
                current_view, candidates=12, candidate_pool="equity_score_union"
            )
            root_ids = [stable_candidate_id(move) for move in root_moves]
            if not root_ids:
                raise ValueError("selected position has no legal ranked root candidates")
            root_hash = hashlib.sha256(
                ",".join(str(value) for value in root_ids).encode("ascii")
            ).hexdigest()
            selected.append({
                "seed": seed,
                "game_index": game_index,
                "reply_turn_index": int(reply_row["turn_index"]),
                "current_turn_index": int(current_row["turn_index"]),
                "previous_view": previous_view,
                "previous_move": previous_move,
                "current_view": current_view,
                "candidate_pool_count": len(root_ids),
                "candidate_pool_sha256": root_hash,
            })
            break
    if len(selected) != 5 or len({(r["seed"], r["game_index"]) for r in selected}) != 5:
        raise ValueError(f"expected five earliest eligible per-game transitions, found {len(selected)}")
    return selected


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
    if model != "uniform":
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
    if model != "uniform" and values["posterior_updates"] != 1:
        raise ValueError(f"posterior update did not succeed: {stats.posterior_fallback_reason}")
    return values


def _bootstrap_state_mean(state_deltas: list[float]) -> list[float]:
    rng = random.Random(4030001)
    n = len(state_deltas)
    means = sorted(
        statistics.fmean(rng.choices(state_deltas, k=n))
        for _ in range(10_000)
    )
    return [means[249], means[9749]]


def run(
    trace_path: Path,
    audit_path: Path,
    output_path: Path,
    failed_attempt_path: Path | None = None,
) -> dict:
    if output_path.exists():
        raise FileExistsError(f"refusing to overwrite M-403 output: {output_path}")
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    states = select_states(trace_path, audit_path, lexicon)
    if failed_attempt_path is not None:
        failed_progress = failed_attempt_path.with_suffix(
            failed_attempt_path.suffix + ".progress.jsonl"
        )
        prior_rows = [
            json.loads(line)
            for line in failed_progress.read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
        if (
            len(prior_rows) != 1
            or prior_rows[0].get("kind") != "manifest"
            or prior_rows[0].get("trace_sha256") != sha256(trace_path)
            or prior_rows[0].get("audit_sha256") != sha256(audit_path)
        ):
            raise ValueError("prior M-403 attempt is not the frozen no-pair warmup failure")
        prior_control_warmup_consumed = True
    else:
        prior_control_warmup_consumed = False
    progress_path = output_path.with_suffix(output_path.suffix + ".progress.jsonl")
    if progress_path.exists():
        raise FileExistsError(f"refusing to overwrite M-403 progress: {progress_path}")
    started = time.perf_counter()
    progress = {
        "kind": "manifest",
        "experiment_id": EXPERIMENT_ID,
        "trace_sha256": sha256(trace_path),
        "audit_sha256": sha256(audit_path),
        "states": [
            {k: v for k, v in state.items() if k not in ("previous_view", "previous_move", "current_view")}
            for state in states
        ],
        "prior_control_warmup_consumed_in_failed_runner": prior_control_warmup_consumed,
    }
    progress_path.parent.mkdir(parents=True, exist_ok=True)
    progress_path.write_text(json.dumps(progress) + "\n", encoding="utf-8")

    results = []
    warmup_seed = _seed(
        states[0]["seed"], states[0]["game_index"], states[0]["current_turn_index"], -1
    )
    if not prior_control_warmup_consumed:
        run_arm(states[0], "uniform", warmup_seed)
    run_arm(states[0], "observed_play_softmax_posterior", warmup_seed)
    for state_index, state in enumerate(states):
        for repetition in range(REPETITIONS):
            if time.perf_counter() - started > WHOLE_CAP_SECONDS:
                raise TimeoutError("M-403 exceeded frozen 600s whole-run cap")
            seed = _seed(state["seed"], state["game_index"], state["current_turn_index"], repetition)
            order = ("uniform", "observed_play_softmax_posterior")
            if (state_index + repetition) % 2:
                order = tuple(reversed(order))
            pair = {}
            for model in order:
                pair[model] = run_arm(state, model, seed)
            record = {
                "state_index": state_index,
                **{k: v for k, v in state.items() if k not in ("previous_view", "previous_move", "current_view")},
                "repetition": repetition,
                "order": list(order),
                "candidate_pool_count": state["candidate_pool_count"],
                "candidate_pool_sha256": state["candidate_pool_sha256"],
                "uniform": pair["uniform"],
                "treatment": pair["observed_play_softmax_posterior"],
            }
            results.append(record)
            with progress_path.open("a", encoding="utf-8") as stream:
                stream.write(json.dumps({"kind": "pair_complete", **record}) + "\n")

    by_state = []
    for state_index in range(len(states)):
        rows = [row for row in results if row["state_index"] == state_index]
        if len(rows) != REPETITIONS:
            raise ValueError("incomplete repetitions for selected state")
        time_deltas = [r["treatment"]["full_decision_wall_ms"] - r["uniform"]["full_decision_wall_ms"] for r in rows]
        posterior_ms = [r["treatment"]["posterior_ms"] for r in rows]
        work_deltas = [r["treatment"]["full_depth2_calls"] - r["uniform"]["full_depth2_calls"] for r in rows]
        by_state.append({
            "state_index": state_index,
            "seed": states[state_index]["seed"],
            "game_index": states[state_index]["game_index"],
            "current_turn_index": states[state_index]["current_turn_index"],
            "paired_time_deltas_ms": time_deltas,
            "median_time_delta_ms": statistics.median(time_deltas),
            "median_treatment_posterior_ms": statistics.median(posterior_ms),
            "paired_full_depth2_call_deltas": work_deltas,
            "treatment_cap_hits": sum(r["treatment"]["cap_hit"] for r in rows),
            "control_cap_hits": sum(r["uniform"]["cap_hit"] for r in rows),
            "treatment_deadline_overruns": sum(r["treatment"]["decision_deadline_overrun_ms"] > 0 for r in rows),
            "control_deadline_overruns": sum(r["uniform"]["decision_deadline_overrun_ms"] > 0 for r in rows),
        })

    state_deltas = [row["median_time_delta_ms"] for row in by_state]
    report = {
        "schema_version": 1,
        "experiment_id": EXPERIMENT_ID,
        "status": "COMPLETE_TIMING_DIAGNOSTIC",
        "interpretation_limit": "Identical-state timing/counter diagnostic only; no move-quality or strength inference.",
        "trace_sha256": sha256(trace_path),
        "audit_sha256": sha256(audit_path),
        "selected_states": len(states),
        "repetitions_per_state": REPETITIONS,
        "complete_pairs": len(results),
        "warmups": 2,
        "warmup_provenance": {
            "prior_failed_attempt_control_warmup_consumed": prior_control_warmup_consumed,
            "resumed_treatment_warmup_run": True,
        },
        "primary_mean_state_median_time_delta_ms": statistics.fmean(state_deltas),
        "primary_median_state_median_time_delta_ms": statistics.median(state_deltas),
        "primary_state_bootstrap_95_ms": _bootstrap_state_mean(state_deltas),
        "state_results": by_state,
        "pairs": results,
        "elapsed_seconds": time.perf_counter() - started,
    }
    output_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trace", type=Path, required=True)
    parser.add_argument("--audit", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument(
        "--failed-attempt",
        type=Path,
        default=None,
        help="prior no-pair attempt whose excluded control warm-up must not be repeated",
    )
    args = parser.parse_args()
    report = run(args.trace, args.audit, args.output, args.failed_attempt)
    print(json.dumps({k: v for k, v in report.items() if k not in ("pairs", "state_results")}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
