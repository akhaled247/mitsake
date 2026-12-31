"""DEV-1491: depth-6 static-equity rollout development probe.

Hypothesis: a full depth-6 static-equity 6x4 rollout can fit the 2,000 ms
decision clock and improve action quality over the champion depth-1 6x4.
Development-only probe on fresh local roots with paired static-equity
terminal continuation. No official seeds or strength claim.
"""
from __future__ import annotations

import hashlib
import json
import os
import random
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "mitsake"), str(ROOT / "mitsake" / "scripts")]
os.environ.setdefault("SCRABBLE_ENGINE", "rust")

import m1381_empirical_wdl_objective as m1381  # noqa: E402
from scrabble_engine.agents import GreedyAgent, SearchAgent, SearchStats  # noqa: E402
from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import Lexicon, default_lexicon_path  # noqa: E402
from scrabble_engine.native_bridge import (  # noqa: E402
    _ensure_trie,
    native_search_choose_depth2,
    native_topk_static_equity,
)

EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
OUT = EXP / "M1491_development_probe.json"
SEED_START = 915501001
SEED_LIMIT = 915501300
TARGET_ROOTS = 48
NWORLDS = 6
WORLD_START = 149110000
BOOTSTRAP_SEED = 149100123
BOOTSTRAPS = 20_000


def move_key(move) -> tuple:
    return (
        move.kind,
        tuple(sorted((p.row, p.col, p.letter, bool(p.is_blank))
                     for p in move.placements)),
        tuple(sorted(move.exchange)),
    )


def make_champion(seed: int) -> SearchAgent:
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


def make_depth6_agent(seed: int) -> SearchAgent:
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


def evaluate_action(view, move, world_seed: int) -> tuple[float, int]:
    game = m1381.terminal.make_world(view, world_seed)
    game.apply(move)
    scores = m1381.terminal.finish(game, random.Random(world_seed ^ 0x4D313438))
    actor = int(view.player)
    diff = int(scores[actor]) - int(scores[1 - actor])
    mp = 1.0 if diff > 0 else 0.5 if diff == 0 else 0.0
    return mp, diff


def boot_ci(values: list[float], seed: int) -> list[float]:
    rng = random.Random(seed)
    n = len(values)
    draws = sorted(statistics.fmean(values[rng.randrange(n)] for _ in range(n))
                   for _ in range(BOOTSTRAPS))
    return [draws[int(0.025 * BOOTSTRAPS) - 1], draws[int(0.975 * BOOTSTRAPS) - 1]]


def main() -> int:
    if OUT.exists():
        raise SystemExit(f"refusing to overwrite {OUT}")
    lex_path = default_lexicon_path()
    lex = Lexicon(lex_path.read_text(encoding="utf-8").splitlines(), name="NWL23", path=lex_path)
    m1381.LEXICON = lex
    m1381.terminal.LEXICON = lex
    m1381.terminal.native_topk_static_equity = native_topk_static_equity
    _ensure_trie(lex)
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

    # Warm native path outside sampled roots.
    warm = Game.new(lex, seed=915501000)
    for _ in range(3):
        warm.apply(greedy.choose(warm.public_view()))
    make_champion(915501000).choose(warm.public_view())

    rows = []
    started = time.perf_counter()
    for index, (seed, view) in enumerate(roots):
        agent_c = make_champion(seed)
        t0 = time.perf_counter()
        move_c = agent_c.choose(view)
        wall_c = (time.perf_counter() - t0) * 1000.0
        agent_6 = make_depth6_agent(seed)
        agent_6._active_decision_started = time.perf_counter()
        stats_6 = SearchStats()
        t0 = time.perf_counter()
        move_6 = native_search_choose_depth2(
            view, agent_6, stats=stats_6, rollout_depth_override=6
        )
        wall_6 = (time.perf_counter() - t0) * 1000.0
        if move_c is None or move_6 is None:
            raise SystemExit(f"missing action at root {index}")
        changed = move_key(move_c) != move_key(move_6)
        mp_deltas, spread_deltas = [], []
        for wi in range(NWORLDS):
            wseed = WORLD_START + index * NWORLDS + wi
            cm, cd = evaluate_action(view, move_c, wseed)
            sm, sd = evaluate_action(view, move_6, wseed)
            mp_deltas.append(sm - cm)
            spread_deltas.append(sd - cd)
        row = {
            "root_index": index,
            "seed": seed,
            "bag": int(view.bag_count),
            "changed": changed,
            "champion_score": int(move_c.score),
            "candidate_score": int(move_6.score),
            "champion_wall_ms": round(wall_c, 3),
            "candidate_wall_ms": round(wall_6, 3),
            "candidate_cap_hit": bool(stats_6.depth2_cap_hit),
            "candidate_trials_full": int(stats_6.depth2_trials_full),
            "candidate_trials_fallback": int(stats_6.depth2_trials_fallback_depth1),
            "proxy_mp_delta": statistics.fmean(mp_deltas),
            "proxy_spread_delta": statistics.fmean(spread_deltas),
        }
        rows.append(row)
        print(json.dumps(row), flush=True)

    mp = [r["proxy_mp_delta"] for r in rows]
    spread = [r["proxy_spread_delta"] for r in rows]
    walls = [r["candidate_wall_ms"] for r in rows]
    result = {
        "experiment": "M1491",
        "research_stage": "mechanism_development",
        "claim_scope": "mechanism_development_only",
        "hypothesis": "A full depth-6 static-equity 6x4 rollout fits the 2,000 ms clock and improves action quality over champion depth-1 6x4 on fresh local roots.",
        "mechanism": "Replace champion depth-1 legacy rollout with native depth-6 legacy-horizon rollout using static-equity reply and counter selection, same 6 candidates x 4 trials, 1,800 ms native cap, exact endgame threshold 6, and score guard.",
        "material_differences": "Prior M1471 tested depth-2 legacy score-inner and M1476 tested depth-2 static-equity inner; neither reached depth 6. M1100's early-only depth-4 reference used a separate Python greedy max-score matrix and failed its screen. This probes a full-game depth-6 static-equity native rollout with paired terminal proxy.",
        "roots": len(rows),
        "local_seeds": [r["seed"] for r in rows],
        "worlds_per_root": NWORLDS,
        "action_changes": sum(r["changed"] for r in rows),
        "candidate_wall_ms": {
            "mean": round(statistics.fmean(walls), 3),
            "max": round(max(walls), 3),
            "over_2000": sum(w > 2000.0 for w in walls),
        },
        "cap_hits": sum(r["candidate_cap_hit"] for r in rows),
        "proxy_mp_delta_mean": statistics.fmean(mp),
        "proxy_mp_delta_ci95": boot_ci(mp, BOOTSTRAP_SEED),
        "proxy_spread_delta_mean": statistics.fmean(spread),
        "proxy_spread_delta_ci95": boot_ci(spread, BOOTSTRAP_SEED + 1),
        "official_seeds_used": False,
        "strength_inference_permitted": False,
        "elapsed_seconds": round(time.perf_counter() - started, 2),
        "rows": rows,
    }
    OUT.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "rows"}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
