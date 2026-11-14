"""M-409 paired diagnostic for the fixed depth-two trial ceiling."""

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

from scrabble_engine.agents import SearchAgent
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.native_bridge import native_rank_search_candidates
from scrabble_engine.search_sampling import stable_candidate_id
from scripts.m310_candidate_audit import _with_zero_streaks
from scripts.m312_posterior_phase_audit import _view

EXPERIMENT_ID = "M-409"
REPETITIONS = 5
WHOLE_CAP_SECONDS = 600.0
TRIALS = {"control": 48, "treatment": 4096}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def select_states(trace_path: Path, audit_path: Path, lexicon):
    audit = json.loads(audit_path.read_text(encoding="utf-8"))
    if audit.get("experiment_id") != "M-407-control-screen" or not audit.get("integrity_pass"):
        raise ValueError("M-407 control audit failed or mismatched")
    summary = audit.get("summary", {})
    if (summary.get("scheduled_games") != 5 or summary.get("completed_valid_games") != 5
            or summary.get("excluded_games") or summary.get("privacy_violations")):
        raise ValueError("M-407 control audit is not the frozen valid 5-game cohort")

    by_game: dict[tuple[int, int], list[dict]] = defaultdict(list)
    with trace_path.open(encoding="utf-8") as stream:
        for line in stream:
            if line.strip():
                row = json.loads(line)
                if row.get("experiment_id") != "M-407-control-screen":
                    raise ValueError("control trace experiment identity mismatch")
                by_game[(int(row["seed"]), int(row["game_index"]))].append(row)

    selected = []
    for (seed, game_index), raw_rows in sorted(by_game.items()):
        rows = _with_zero_streaks(sorted(raw_rows, key=lambda row: int(row["turn_index"])))
        for row in rows:
            if int(row["turn_index"]) < 2 or row.get("agent_id") != "search":
                continue
            view = _view(row, lexicon)
            first = native_rank_search_candidates(view, candidates=12, candidate_pool="equity_score_union")
            second = native_rank_search_candidates(view, candidates=12, candidate_pool="equity_score_union")
            ids = [stable_candidate_id(move) for move in first]
            ids2 = [stable_candidate_id(move) for move in second]
            if not ids or ids != ids2:
                raise ValueError("root candidate preflight was empty or nondeterministic")
            selected.append({
                "seed": seed,
                "game_index": game_index,
                "turn_index": int(row["turn_index"]),
                "view": view,
                "root_moves": first,
                "candidate_count": len(ids),
                "candidate_hash": hashlib.sha256(",".join(map(str, ids)).encode("ascii")).hexdigest(),
            })
            break
    if len(selected) != 5 or len({(s["seed"], s["game_index"]) for s in selected}) != 5:
        raise ValueError(f"expected one earliest eligible state per game; got {len(selected)}")
    return selected


def run_arm(state: dict, arm: str, seed: int) -> dict:
    agent = SearchAgent(
        seed=seed, candidates=12, trials=TRIALS[arm], exact_endgame_tile_threshold=6,
        opponent_rack_model="uniform", reply_eval="max_score", rollout_utility="legacy",
        rollout_depth=2, rollout_depth_ms_cap=6000.0, candidate_pool="equity_score_union",
        depth2_objective="spread", depth2_transition="legacy", depth2_rack_sampling="uniform",
        search_clock_policy="flat", search_depth2_allocator="uniform",
        reject_score_sacrifice_override=True, total_decision_deadline_ms=6000.0,
        search_decision_deadline_reserve_ms=250.0,
    )
    started = time.perf_counter()
    chosen = agent.choose(state["view"])
    outer_ms = (time.perf_counter() - started) * 1000.0
    if chosen is None or not any(chosen == play for play in state["root_moves"]):
        raise ValueError("search did not return a legal play")
    stats = agent.last_stats
    if stats is None:
        raise RuntimeError("search returned without SearchStats")
    record = {
        "requested_trials": TRIALS[arm],
        "full_decision_wall_ms": float(stats.full_decision_wall_ms),
        "outer_wall_ms": outer_ms,
        "root_movegen_ms": float(stats.root_movegen_ms),
        "native_search_call_ms": float(stats.native_search_call_ms),
        "full_depth2_calls": int(stats.depth2_trials_full),
        "depth1_fallback_calls": int(stats.depth2_trials_fallback_depth1),
        "cap_hit": bool(stats.depth2_cap_hit),
        "effective_cap_ms": float(stats.depth2_effective_cap_ms),
        "deadline_overrun_ms": float(stats.decision_deadline_overrun_ms),
    }
    for key, value in record.items():
        if isinstance(value, float) and (not math.isfinite(value) or value < 0):
            raise ValueError(f"invalid {key}={value}")
    return record


def position_seed(state: dict, repetition: int) -> int:
    raw = f"M409:{state['seed']}:{state['game_index']}:{state['turn_index']}:{repetition}".encode("ascii")
    return int.from_bytes(hashlib.sha256(raw).digest()[:8], "little")


def run(trace: Path, audit: Path, output: Path):
    if output.exists():
        raise FileExistsError(f"refusing to overwrite {output}")
    progress = output.with_suffix(output.suffix + ".progress.jsonl")
    if progress.exists():
        raise FileExistsError(f"refusing to overwrite {progress}")
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    states = select_states(trace, audit, lexicon)
    progress.parent.mkdir(parents=True, exist_ok=True)
    started = time.perf_counter()
    with progress.open("x", encoding="utf-8") as stream:
        stream.write(json.dumps({
            "kind": "manifest", "experiment_id": EXPERIMENT_ID,
            "trace_sha256": sha256(trace), "audit_sha256": sha256(audit),
            "states": [{k: v for k, v in s.items() if k not in ("view", "root_moves")} for s in states],
            "trials": TRIALS, "repetitions": REPETITIONS,
        }) + "\n")
        stream.flush()
        # Excluded warmups, one per arm, before measured pairs.
        run_arm(states[0], "control", position_seed(states[0], -1))
        run_arm(states[0], "treatment", position_seed(states[0], -1))
        pairs = []
        for si, state in enumerate(states):
            for rep in range(REPETITIONS):
                if time.perf_counter() - started > WHOLE_CAP_SECONDS:
                    raise TimeoutError("M-409 exceeded its preregistered 600s whole-run cap")
                seed = position_seed(state, rep)
                order = ["control", "treatment"] if (si + rep) % 2 == 0 else ["treatment", "control"]
                arms = {arm: run_arm(state, arm, seed) for arm in order}
                pair = {"state_index": si, "repetition": rep, "order": order,
                        "candidate_count": state["candidate_count"],
                        "candidate_hash": state["candidate_hash"], "arms": arms}
                pairs.append(pair)
                stream.write(json.dumps({"kind": "pair", **pair}) + "\n")
                stream.flush()
    state_results = []
    for i, state in enumerate(states):
        subset = [p for p in pairs if p["state_index"] == i]
        c = [p["arms"]["control"]["full_depth2_calls"] for p in subset]
        t = [p["arms"]["treatment"]["full_depth2_calls"] for p in subset]
        ratios = [((b - a) / a if a else None) for a, b in zip(c, t)]
        state_results.append({
            "state_index": i, "seed": state["seed"], "game_index": state["game_index"],
            "turn_index": state["turn_index"], "candidate_count": state["candidate_count"],
            "candidate_hash": state["candidate_hash"],
            "control_median_full_calls": statistics.median(c),
            "treatment_median_full_calls": statistics.median(t),
            "median_relative_full_call_change": statistics.median(r for r in ratios if r is not None),
        })
    all_treatment = [p["arms"]["treatment"] for p in pairs]
    overruns = sorted(r["deadline_overrun_ms"] for r in all_treatment)
    p90 = overruns[min(len(overruns) - 1, math.ceil(0.9 * len(overruns)) - 1)]
    gate_states = sum(s["median_relative_full_call_change"] >= .20 for s in state_results)
    cap_rate = sum(r["cap_hit"] for r in all_treatment) / len(all_treatment)
    result = {
        "experiment_id": EXPERIMENT_ID, "status": "complete",
        "trace_sha256": sha256(trace), "audit_sha256": sha256(audit),
        "pairs": len(pairs), "states": state_results,
        "treatment_cap_hit_rate": cap_rate, "treatment_p90_overrun_ms": p90,
        "states_with_at_least_20pct_median_full_call_gain": gate_states,
        "mechanism_gate_pass": len(pairs) == 25 and gate_states >= 3 and cap_rate >= .80 and p90 <= 250.0,
        "interpretation_limit": "Compute/search-control feasibility only; no move-quality or strength claim.",
        "raw_pairs": pairs,
    }
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--trace", type=Path, required=True)
    parser.add_argument("--audit", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(run(args.trace, args.audit, args.output), indent=2))


if __name__ == "__main__":
    main()
