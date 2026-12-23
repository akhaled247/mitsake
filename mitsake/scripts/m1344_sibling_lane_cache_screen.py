from __future__ import annotations

import hashlib
import json
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [
    str(ROOT / "mitsake"),
    str(ROOT / "mitsake" / "scripts"),
    str(ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"),
]
import m1273_native_root_error_decomposition as source
import scrabble_native
from scrabble_engine.agents import SearchAgent

OUT = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
PREREG = OUT / "M1344_native_sibling_lane_cache_preregistration.md"
RESULT = OUT / "M1344_native_sibling_lane_cache_screen.json"
SEED = 13440101


def action_key(move):
    return [move.kind, sorted((p.row, p.col, p.letter, p.is_blank) for p in move.placements), move.exchange]


def decide(view, position_seed: int, enabled: bool):
    agent = SearchAgent(
        seed=position_seed,
        candidates=6,
        trials=4,
        rollout_depth=2,
        exact_endgame=True,
        search_depth2_movegen_context_cache=True,
        search_depth2_sibling_lane_cache=enabled,
    )
    started = time.perf_counter()
    move = agent.choose(view)
    wall_ms = (time.perf_counter() - started) * 1000.0
    stats = agent.last_stats
    if stats is None or stats.simulations != 24 or stats.depth2_trials_full != 24:
        raise RuntimeError("depth-two support was incomplete")
    return {
        "action": action_key(move),
        "wall_ms": wall_ms,
        "native_ms": stats.native_search_call_ms,
        "context_reused": stats.depth2_movegen_contexts_reused,
        "lane_cache": list(scrabble_native.last_sibling_lane_cache_stats()),
        "trials": stats.simulations,
    }


def run():
    if not PREREG.is_file() or RESULT.exists():
        raise RuntimeError("preregistration missing or output already exists")
    positions, trace_hashes = source.collect_positions()
    selected = [p for phase in ("early", "middle", "late") for p in positions[phase]]
    lexicon = source.get_cached_lexicon(source.default_lexicon_path())

    # Warm each mode on the same excluded position before timing the registered set.
    warm_view = source.codec.parse_view(selected[0]["view"], lexicon)
    decide(warm_view, SEED - 1, False)
    decide(warm_view, SEED - 1, True)

    roots = []
    for index, position in enumerate(selected):
        view = source.codec.parse_view(position["view"], lexicon)
        seed = SEED + index
        order = (False, True) if index % 2 == 0 else (True, False)
        pair = {}
        for enabled in order:
            pair[enabled] = decide(view, seed, enabled)
        roots.append({
            "cluster": position["cluster"],
            "game_index": position["game_index"],
            "bag_count": position["bag_count"],
            "order": ["cache" if enabled else "control" for enabled in order],
            "control": pair[False],
            "cache": pair[True],
            "same_action": pair[False]["action"] == pair[True]["action"],
        })
    control = [root["control"]["wall_ms"] for root in roots]
    candidate = [root["cache"]["wall_ms"] for root in roots]
    ratios = [new / old for old, new in zip(control, candidate)]
    data = {
        "experiment": "M1344",
        "stage": "bounded_native_cache_activation_and_clock_screen",
        "strength_inference_permitted": False,
        "protocol_outcomes_read": False,
        "roots": len(roots),
        "rollout_depth": 2,
        "candidate_support": 6,
        "trials_per_candidate": 4,
        "control_context_cache": True,
        "cache_capacity_per_worker": 4096,
        "same_action_roots": sum(root["same_action"] for root in roots),
        "total_roots": len(roots),
        "total_cache_hits": sum(root["cache"]["lane_cache"][0] for root in roots),
        "total_cache_misses": sum(root["cache"]["lane_cache"][1] for root in roots),
        "peak_cache_entries": max((root["cache"]["lane_cache"][2] for root in roots), default=0),
        "median_control_wall_ms": statistics.median(control),
        "median_cache_wall_ms": statistics.median(candidate),
        "median_paired_wall_ratio": statistics.median(ratios),
        "roots_over_5pct_slower": sum(ratio > 1.05 for ratio in ratios),
        "source_sha256": {},
        "trace_sha256": trace_hashes,
        "records": roots,
    }
    for rel in [
        "mitsake/scripts/m1344_sibling_lane_cache_screen.py",
        "ai-vault-scrabble/AI_Vault/experiments/M1344_native_sibling_lane_cache_preregistration.md",
        "mitsake/scrabble_native/src/movegen.rs",
        "mitsake/scrabble_native/src/lib.rs",
        "mitsake/scrabble_native/src/search.rs",
        "mitsake/scrabble_engine/agents.py",
        "mitsake/scrabble_engine/native_bridge.py",
    ]:
        data["source_sha256"][rel] = hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()
    RESULT.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in data.items() if k not in ("records", "source_sha256", "trace_sha256")}, indent=2))


if __name__ == "__main__":
    run()
