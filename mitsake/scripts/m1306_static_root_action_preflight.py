"""Fresh outcome-blind activation and contract screen for M1306."""
from __future__ import annotations

import hashlib
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
sys.path.insert(0, str(ROOT))

from scrabble_engine.agents import SearchAgent
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.m692_public_data import serialize_view
from scrabble_engine.native_bridge import native_rank_search_candidates

SEED_START, SEED_END, TARGET = 13060065, 13060096, 12
BAG_MIN, BAG_MAX = 15, 60


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def key(move) -> list:
    return [[int(p.row), int(p.col), str(p.letter), bool(p.is_blank)] for p in move.placements]


def agent(seed: int, *, static: bool = False) -> SearchAgent:
    return SearchAgent(
        seed=seed, candidates=6, trials=4, rollout_depth=1,
        candidate_pool="equity", reply_eval="max_score", rollout_utility="legacy",
        exact_endgame=True, exact_endgame_tile_threshold=6,
        reject_score_sacrifice_override=True,
        total_decision_deadline_ms=2000.0,
        search_cooperative_movegen_deadline=True,
        search_decision_deadline_reserve_ms=20.0,
        static_root_ablation=static,
    )


def main() -> int:
    out = EXP / "M1306_static_root_action_preflight.json"
    views_out = EXP / "M1306_static_root_action_preflight_views.json"
    if out.exists() or views_out.exists():
        raise FileExistsError("M1306 action preflight outputs exist")
    lex = get_cached_lexicon(default_lexicon_path())
    rows = []
    started = time.perf_counter()
    for seed in range(SEED_START, SEED_END + 1):
        game = Game.new(lex, seed=seed, endgame_mode="wespa_double")
        agents = {seat: agent(seed * 17 + seat) for seat in (0, 1)}
        for ply in range(140):
            if game.over:
                break
            view = game.public_view()
            actor_agent = agents[view.player]
            pre_rng = actor_agent.rng.getstate()
            pre_index = actor_agent.decision_index
            before = time.perf_counter()
            baseline = actor_agent.choose(view)
            baseline_ms = (time.perf_counter() - before) * 1000.0
            if BAG_MIN <= view.bag_count <= BAG_MAX and baseline.kind == "play":
                static_agent = agent(actor_agent._search_seed, static=True)
                static_agent.rng.setstate(pre_rng)
                static_agent.decision_index = pre_index
                before = time.perf_counter()
                static_move = static_agent.choose(view)
                static_ms = (time.perf_counter() - before) * 1000.0
                ranked = native_rank_search_candidates(
                    view, candidates=6, candidate_pool="equity")
                rank_one_matches = bool(ranked) and key(static_move) == key(ranked[0])
                baseline_simulations = int(actor_agent.last_stats.simulations)
                static_simulations = int(static_agent.last_stats.simulations)
                if baseline_simulations != 24 or static_simulations != 0:
                    raise RuntimeError(
                        f"simulation contract mismatch: baseline={baseline_simulations}, static={static_simulations}"
                    )
                if not rank_one_matches:
                    raise RuntimeError("static treatment differs from static-equity rank one")
                baseline_game = Game.from_dict(game.to_dict(), lex)
                static_game = Game.from_dict(game.to_dict(), lex)
                baseline_game.apply(baseline)
                static_game.apply(static_move)
                baseline_game.assert_tile_invariant()
                static_game.assert_tile_invariant()
                raw_view = serialize_view(view)
                rows.append({
                    "seed": seed, "ply": ply, "bag_count": int(view.bag_count),
                    "board": raw_view["board"], "rack": raw_view["rack"],
                    "unseen": raw_view["unseen"],
                    "baseline_key": key(baseline), "static_key": key(static_move),
                    "changed": key(baseline) != key(static_move),
                    "baseline_simulations": baseline_simulations,
                    "static_simulations": static_simulations,
                    "baseline_wall_ms": baseline_ms, "static_wall_ms": static_ms,
                    "rank_one_matches": rank_one_matches,
                })
                break
            game.apply(baseline)
        if len(rows) == TARGET:
            break
    elapsed = time.perf_counter() - started
    if len(rows) != TARGET or len({r["seed"] for r in rows}) != TARGET:
        raise RuntimeError(f"only found {len(rows)}/{TARGET} unique eligible roots")
    with views_out.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump({"experiment": "M1306", "selection": "first champion play, bag 15-60 per seed",
                   "views": rows}, stream, separators=(",", ":"), allow_nan=False)
        stream.write("\n")
    summary = {
        "experiment": "M1306", "status": "PREFLIGHT_PASS",
        "views": len(rows), "distinct_seed_clusters": len({r["seed"] for r in rows}),
        "action_changes": sum(r["changed"] for r in rows),
        "change_fraction": sum(r["changed"] for r in rows) / len(rows),
        "baseline_simulations": sorted(set(r["baseline_simulations"] for r in rows)),
        "static_simulations": sorted(set(r["static_simulations"] for r in rows)),
        "rank_one_identity_all": all(r["rank_one_matches"] for r in rows),
        "baseline_wall_ms_mean": sum(r["baseline_wall_ms"] for r in rows) / len(rows),
        "static_wall_ms_mean": sum(r["static_wall_ms"] for r in rows) / len(rows),
        "collection_and_decision_seconds": elapsed,
        "strength_claim": False,
        "views_sha256": sha(views_out), "runner_sha256": sha(Path(__file__).resolve()),
    }
    with out.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(summary, stream, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps(summary, indent=2), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
