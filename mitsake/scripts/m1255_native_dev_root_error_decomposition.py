"""Native-backend development screen for M1253 root decisions on M1126 traces.

Choices use the production Rust depth-1 path and the M1253 6x4 equity pool.
The independent depth-2 root-value matrix is inherited from M1254 and checked
against reconstructed roots. This is diagnostic evidence, not a strength test.
"""
from __future__ import annotations

import json
import math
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
INPUT = EXP / "M1254_dev_root_error_decomposition.json"
OUTPUT = EXP / "M1255_native_dev_root_error_decomposition.json"
REPLICATES = 16
SEED = 125503021


def move_key(move) -> list:
    return [move.kind, [list((p.row, p.col, p.letter, p.is_blank)) for p in move.placements]]


def interval(values: list[float], seed: int) -> list[float]:
    rng = random.Random(seed)
    n = len(values)
    draws = sorted(sum(values[rng.randrange(n)] for _ in range(n)) / n for _ in range(20_000))
    return [draws[499], draws[19_499]]


def entropy(counts: list[int]) -> float:
    total = sum(counts)
    return -sum((n / total) * math.log2(n / total) for n in counts if n)


def main() -> int:
    if OUTPUT.exists():
        raise SystemExit(f"refusing to overwrite {OUTPUT}")
    prior_result = json.loads(INPUT.read_text(encoding="utf-8"))
    selected, _ = prior.trace_positions()
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    _ensure_trie(lexicon)
    rows = []
    for phase in ("early", "middle", "late"):
        prior_rows = [r for r in prior_result["rows"] if r["phase"] == phase]
        for position, prior_row in zip(selected[phase], prior_rows, strict=True):
            view = parse_view(position["view"], lexicon)
            legal = generate_plays(view.board, view.rack, lexicon)
            roots = _rank_search_candidates(
                legal, view, candidates=6, candidate_pool="equity_score_union"
            )
            if [move_key(m) for m in roots] != prior_row["candidate_root_keys"]:
                raise RuntimeError("M1254 candidate roots differ from reconstructed M1126 view")
            root_index = {json.dumps(move_key(m), separators=(",", ":")): i for i, m in enumerate(roots)}
            paired = []
            for rep in range(REPLICATES):
                seed = SEED ^ (position["cluster"] << 12) ^ (position["bag_count"] << 4) ^ rep
                selected_pair = []
                for guard in (False, True):
                    agent = SearchAgent(
                        seed=seed, candidates=6, trials=4, rollout_depth=1,
                        exact_endgame=True, candidate_pool="equity",
                        decision_trace=False, reject_score_sacrifice_override=guard,
                    )
                    if not agent._rust_rollout_eligible():
                        raise RuntimeError("native production path is unavailable")
                    move = agent.choose(view)
                    if agent.last_stats is None or agent.last_stats.simulations != 24:
                        raise RuntimeError("native decision did not complete the 6x4 trial plan")
                    key = json.dumps(move_key(move), separators=(",", ":"))
                    if key not in root_index:
                        raise RuntimeError("native selected move is outside its legal root support")
                    selected_pair.append(root_index[key])
                paired.append(selected_pair)
            ref = prior_row["depth2_world_means"]
            deltas = [ref[guarded] - ref[raw] for raw, guarded in paired]
            raw_counts = [sum(pair[0] == i for pair in paired) for i in range(6)]
            guarded_counts = [sum(pair[1] == i for pair in paired) for i in range(6)]
            rows.append({
                "phase": phase, "cluster": position["cluster"],
                "game_index": position["game_index"], "bag_count": position["bag_count"],
                "native_paired_choice_indices": paired,
                "raw_choice_counts": raw_counts, "guarded_choice_counts": guarded_counts,
                "guard_overrides": sum(a != b for a, b in paired),
                "independent_depth2_guard_value_delta": sum(deltas) / len(deltas),
                "reference_depth2_root_means": ref,
            })
            print(f"{phase} cluster={position['cluster']} bag={position['bag_count']} "
                  f"guard={rows[-1]['guard_overrides']}/{REPLICATES}", flush=True)

    view_guard_deltas = [r["independent_depth2_guard_value_delta"] for r in rows]
    raw_modal = [max(r["raw_choice_counts"]) / REPLICATES for r in rows]
    guarded_modal = [max(r["guarded_choice_counts"]) / REPLICATES for r in rows]
    payload = {
        "experiment": "M1255", "stage": "native_backend_development_diagnostic",
        "strength_inference_permitted": False,
        "backend": "Rust native SearchAgent depth-1 path; decision_trace disabled",
        "configuration": {"candidates": 6, "trials": 4, "rollout_depth": 1,
                          "candidate_pool": "equity", "workers_env": 4,
                          "replicates_per_position": REPLICATES},
        "reference": "M1254 independent depth-2 32-world root values; roots hash-checked",
        "seed": SEED, "positions": len(rows),
        "metrics": {
            "native_guard_override_rate": sum(r["guard_overrides"] for r in rows) / (len(rows) * REPLICATES),
            "raw_mean_modal_choice_share": sum(raw_modal) / len(raw_modal),
            "guarded_mean_modal_choice_share": sum(guarded_modal) / len(guarded_modal),
            "mean_guard_value_delta": sum(view_guard_deltas) / len(view_guard_deltas),
            "guard_value_delta_position_bootstrap_ci95": interval(view_guard_deltas, SEED + 1),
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
