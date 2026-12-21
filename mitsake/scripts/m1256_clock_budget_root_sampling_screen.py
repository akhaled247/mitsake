"""Compare 6x4 vs 6x64 native depth-1 choices under the same 2s clock.

Development-only screen on the M1126 positions selected for M1254. The root
value reference comes from 32 independent native depth-2 worlds per root.
"""
from __future__ import annotations

import json
import random
from pathlib import Path

import m1254_dev_root_error_decomposition as prior
from M1127_static_exchange_opportunity_diagnostic import parse_view
from scrabble_engine.agents import SearchAgent, _rank_search_candidates
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays
from scrabble_engine.native_bridge import _ensure_trie

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
REFERENCE = EXP / "M1254_dev_root_error_decomposition.json"
OUTPUT = EXP / "M1256_clock_budget_root_sampling_screen.json"
SEED = 125603021
REPLICATES = 4
DEADLINE_MS = 2_000.0


def key(move) -> list:
    return [move.kind, [list((p.row, p.col, p.letter, p.is_blank)) for p in move.placements]]


def interval(values: list[float]) -> list[float]:
    rng = random.Random(SEED + 1)
    n = len(values)
    draws = sorted(sum(values[rng.randrange(n)] for _ in range(n)) / n for _ in range(20_000))
    return [draws[499], draws[19_499]]


def main() -> int:
    if OUTPUT.exists():
        raise SystemExit(f"refusing to overwrite {OUTPUT}")
    reference = json.loads(REFERENCE.read_text(encoding="utf-8-sig"))
    selected, _ = prior.trace_positions()
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    _ensure_trie(lexicon)
    rows = []
    for phase in ("early", "middle", "late"):
        ref_rows = [r for r in reference["rows"] if r["phase"] == phase]
        for position, ref_row in zip(selected[phase], ref_rows, strict=True):
            view = parse_view(position["view"], lexicon)
            legal = generate_plays(view.board, view.rack, lexicon)
            roots = _rank_search_candidates(legal, view, candidates=6, candidate_pool="equity_score_union")
            if [key(m) for m in roots] != ref_row["candidate_root_keys"]:
                raise RuntimeError("M1254 roots differ from reconstructed development view")
            root_index = {json.dumps(key(m), separators=(",", ":")): i for i, m in enumerate(roots)}
            paired = []
            for rep in range(REPLICATES):
                seed = SEED ^ (position["cluster"] << 12) ^ (position["bag_count"] << 4) ^ rep
                decision_pair = []
                for trials in (4, 64):
                    agent = SearchAgent(
                        seed=seed, candidates=6, trials=trials, rollout_depth=1,
                        exact_endgame=True, candidate_pool="equity",
                        decision_trace=False, reject_score_sacrifice_override=True,
                        total_decision_deadline_ms=DEADLINE_MS,
                        search_decision_deadline_reserve_ms=20.0,
                        search_cooperative_movegen_deadline=True,
                    )
                    if not agent._rust_rollout_eligible():
                        raise RuntimeError("native depth-1 backend unavailable")
                    move = agent.choose(view)
                    if agent.last_stats is None:
                        raise RuntimeError("native SearchAgent produced no decision stats")
                    root = root_index.get(json.dumps(key(move), separators=(",", ":")))
                    if root is None or root >= 6:
                        raise RuntimeError("selected move fell outside the six equity roots")
                    decision_pair.append({
                        "root": root,
                        "completed_trials": int(agent.last_stats.simulations),
                        "wall_ms": float(agent.last_stats.full_decision_wall_ms),
                    })
                paired.append(decision_pair)
            ref = [float(x) for x in ref_row["depth2_world_means"]]
            paired_value_deltas = [ref[pair[1]["root"]] - ref[pair[0]["root"]] for pair in paired]
            rows.append({
                "phase": phase, "cluster": position["cluster"],
                "game_index": position["game_index"], "bag_count": position["bag_count"],
                "paired_decisions": paired,
                "mean_independent_depth2_delta_6x64_minus_6x4": sum(paired_value_deltas) / len(paired_value_deltas),
            })
            print(f"{phase} cluster={position['cluster']} bag={position['bag_count']} "
                  f"trials64={sum(x[1]['completed_trials'] for x in paired)}/{REPLICATES*384} "
                  f"wall64={sum(x[1]['wall_ms'] for x in paired)/REPLICATES:.0f}ms", flush=True)
    view_deltas = [r["mean_independent_depth2_delta_6x64_minus_6x4"] for r in rows]
    control_times = [p[0]["wall_ms"] for r in rows for p in r["paired_decisions"]]
    candidate_times = [p[1]["wall_ms"] for r in rows for p in r["paired_decisions"]]
    control_trials = [p[0]["completed_trials"] for r in rows for p in r["paired_decisions"]]
    candidate_trials = [p[1]["completed_trials"] for r in rows for p in r["paired_decisions"]]
    payload = {
        "experiment": "M1256", "stage": "clock_budget_development_screen",
        "strength_inference_permitted": False,
        "configuration": {"backend": "Rust native", "workers_env": 4,
                          "clock_ms": DEADLINE_MS, "reserve_ms": 20,
                          "control": "6 candidates x 4 trials", "candidate": "6 candidates x 64 trials",
                          "paired_replicates_per_position": REPLICATES},
        "seed": SEED, "positions": len(rows),
        "metrics": {
            "mean_independent_depth2_delta_6x64_minus_6x4": sum(view_deltas) / len(view_deltas),
            "position_bootstrap_ci95": interval(view_deltas),
            "mean_control_wall_ms": sum(control_times) / len(control_times),
            "mean_candidate_wall_ms": sum(candidate_times) / len(candidate_times),
            "candidate_p95_wall_ms": sorted(candidate_times)[round(0.95 * (len(candidate_times) - 1))],
            "candidate_deadline_near_count_ge1900ms": sum(t >= 1900 for t in candidate_times),
            "mean_control_completed_trials": sum(control_trials) / len(control_trials),
            "mean_candidate_completed_trials": sum(candidate_trials) / len(candidate_trials),
            "candidate_partial_trial_decisions": sum(t < 384 for t in candidate_trials),
        },
        "rows": rows,
    }
    with OUTPUT.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(payload, stream, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps({"output": str(OUTPUT), "metrics": payload["metrics"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
