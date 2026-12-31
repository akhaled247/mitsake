"""EXPL-1490: depth-6 static-equity rollout timing and action probe.

Public-information-only exploratory diagnostic on fresh local Greedy-prefix
roots. Compares champion depth-1 6x4, depth-2 static-equity 6x4, and depth-6
static-equity 6x4. No official seeds, Macondo, or engine/default change.
"""
from __future__ import annotations

import hashlib
import json
import os
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
os.environ.setdefault("SCRABBLE_ENGINE", "rust")

from scrabble_engine.agents import GreedyAgent, SearchAgent, SearchStats  # noqa: E402
from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.native_bridge import (  # noqa: E402
    _ensure_trie,
    native_search_choose_depth2,
)

EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
OUT = EXP / "EXPL1490_deep_rollout_probe.json"
SEED_START = 915500101
SEED_LIMIT = 915500300
TARGET_ROOTS = 24


def move_key(move) -> tuple:
    return (
        move.kind,
        tuple(sorted((p.row, p.col, p.letter, bool(p.is_blank))
                     for p in move.placements)),
        tuple(sorted(move.exchange)),
    )


def make_agent(seed: int, *, depth: int) -> SearchAgent:
    if depth == 1:
        return SearchAgent(
            seed=seed,
            candidates=6,
            trials=4,
            rollout_depth=1,
            rollout_depth_ms_cap=2500.0,
            exact_endgame=True,
            exact_endgame_tile_threshold=6,
            candidate_pool="equity",
            reply_eval="max_score",
            rollout_utility="legacy",
            reject_score_sacrifice_override=True,
            total_decision_deadline_ms=2000.0,
            search_decision_deadline_reserve_ms=20.0,
            search_cooperative_movegen_deadline=True,
        )
    if depth in (2, 6):
        return SearchAgent(
            seed=seed,
            candidates=6,
            trials=4,
            rollout_depth=2,
            rollout_depth_ms_cap=1800.0,
            exact_endgame=True,
            exact_endgame_tile_threshold=6,
            candidate_pool="equity",
            reply_eval="max_score",
            rollout_utility="legacy",
            depth2_inner_eval="static_equity",
            reject_score_sacrifice_override=True,
            total_decision_deadline_ms=2000.0,
            search_decision_deadline_reserve_ms=20.0,
            search_cooperative_movegen_deadline=True,
        )
    raise ValueError(depth)


def collect_roots(lex) -> list[tuple[int, object]]:
    greedy = GreedyAgent()
    roots = []
    for seed in range(SEED_START, SEED_LIMIT + 1):
        if len(roots) >= TARGET_ROOTS:
            break
        game = Game.new(lex, seed=seed)
        for _ in range(3):
            if game.over:
                break
            game.apply(greedy.choose(game.public_view()))
        if game.over:
            continue
        roots.append((seed, game.public_view(game.turn)))
    if len(roots) != TARGET_ROOTS:
        raise SystemExit(f"expected {TARGET_ROOTS} roots, got {len(roots)}")
    return roots


def main() -> int:
    if OUT.exists():
        raise SystemExit(f"refusing to overwrite {OUT}")
    lex = get_cached_lexicon(str(default_lexicon_path()))
    _ensure_trie(lex)
    roots = collect_roots(lex)
    # Warm native code without touching the sampled roots.
    warm_game = Game.new(lex, seed=915500100)
    for _ in range(3):
        warm_game.apply(GreedyAgent().choose(warm_game.public_view()))
    make_agent(915500100, depth=1).choose(warm_game.public_view())

    rows = []
    started = time.perf_counter()
    for index, (seed, view) in enumerate(roots):
        times = {}
        moves = {}
        stats_by_arm = {}
        for arm, depth in (("champion", 1), ("depth2", 2), ("depth6", 6)):
            agent = make_agent(seed, depth=depth)
            t0 = time.perf_counter()
            if depth == 1:
                move = agent.choose(view)
                stats = agent.last_stats
            else:
                agent._active_decision_started = time.perf_counter()
                stats = SearchStats()
                move = native_search_choose_depth2(
                    view, agent, stats=stats, rollout_depth_override=depth
                )
            wall_ms = (time.perf_counter() - t0) * 1000.0
            if move is None:
                raise SystemExit(f"missing move at root {index} arm {arm}")
            moves[arm] = move
            times[arm] = wall_ms
            stats_by_arm[arm] = {
                "cap_hit": bool(getattr(stats, "depth2_cap_hit", False)),
                "depth2_trials_full": int(getattr(stats, "depth2_trials_full", 0)),
                "depth2_trials_fallback_depth1": int(
                    getattr(stats, "depth2_trials_fallback_depth1", 0)
                ),
                "completed_trials": int(getattr(stats, "completed_trials", 0)),
            }
        row = {
            "root_index": index,
            "seed": seed,
            "bag": int(view.bag_count),
            "champion_ms": round(times["champion"], 3),
            "depth2_ms": round(times["depth2"], 3),
            "depth6_ms": round(times["depth6"], 3),
            "champion_key": hashlib.sha256(
                json.dumps(move_key(moves["champion"]), separators=(",", ":")).encode()
            ).hexdigest()[:16],
            "depth2_key": hashlib.sha256(
                json.dumps(move_key(moves["depth2"]), separators=(",", ":")).encode()
            ).hexdigest()[:16],
            "depth6_key": hashlib.sha256(
                json.dumps(move_key(moves["depth6"]), separators=(",", ":")).encode()
            ).hexdigest()[:16],
            "depth6_changed_vs_champion": move_key(moves["depth6"])
            != move_key(moves["champion"]),
            "depth6_changed_vs_depth2": move_key(moves["depth6"])
            != move_key(moves["depth2"]),
            "champion_score": int(moves["champion"].score),
            "depth2_score": int(moves["depth2"].score),
            "depth6_score": int(moves["depth6"].score),
            "stats": stats_by_arm,
        }
        rows.append(row)
        print(json.dumps(row), flush=True)

    def summarize(arm: str) -> dict:
        vals = [r[f"{arm}_ms"] for r in rows]
        ordered = sorted(vals)
        return {
            "mean_ms": round(statistics.fmean(vals), 3),
            "median_ms": round(statistics.median(vals), 3),
            "p95_ms": round(ordered[int(0.95 * (len(ordered) - 1))], 3),
            "max_ms": round(max(vals), 3),
            "over_2000": sum(v > 2000.0 for v in vals),
            "over_2050": sum(v > 2050.0 for v in vals),
            "over_2100": sum(v > 2100.0 for v in vals),
        }

    result = {
        "exploration_id": "EXPL-1490",
        "research_stage": "exploration",
        "claim_scope": "exploratory_only",
        "question": "Does depth-6 static-equity rollout fit the 2,000 ms decision clock on fresh local roots, and how often does it change the champion action?",
        "diagnostic": "Fresh public-only Greedy-prefix roots; champion depth-1 6x4; depth-2 and depth-6 static-equity 6x4; direct native search with same 1,800 ms cap; no outcomes, Macondo, or official seeds.",
        "roots": len(rows),
        "local_seeds": [r["seed"] for r in rows],
        "timing": {arm: summarize(arm) for arm in ("champion", "depth2", "depth6")},
        "depth6_changed_vs_champion": sum(r["depth6_changed_vs_champion"] for r in rows),
        "depth6_changed_vs_depth2": sum(r["depth6_changed_vs_depth2"] for r in rows),
        "depth6_cap_hits": sum(r["stats"]["depth6"]["cap_hit"] for r in rows),
        "depth2_cap_hits": sum(r["stats"]["depth2"]["cap_hit"] for r in rows),
        "elapsed_seconds": round(time.perf_counter() - started, 2),
        "official_seeds_used": False,
        "strength_inference_permitted": False,
        "rows": rows,
    }
    OUT.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "rows"}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
