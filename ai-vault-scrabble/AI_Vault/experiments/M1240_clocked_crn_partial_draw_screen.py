"""M1240: live-budget CRN/partial opponent-rack sampling screen."""
from __future__ import annotations

import copy
import hashlib
import json
import math
import random
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
EXP = Path(__file__).resolve().parent
PREREG = EXP / "M1240_clocked_crn_partial_draw_screen_preregistration.md"
OUT = EXP / "M1240_clocked_crn_partial_draw_screen_results.json"
STOP = EXP / "M1240_clocked_crn_partial_draw_screen_integrity_stop.json"
sys.path.insert(0, str(ROOT / "mitsake"))

from scrabble_engine.agents import (  # noqa: E402
    GreedyAgent,
    SearchAgent,
    _rank_search_candidates,
    diagnostic_shared_trial_racks,
)
from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.moves import notation  # noqa: E402
from scrabble_engine.native_bridge import native_diagnostic_depth2_trial_value  # noqa: E402

SEEDS = tuple(range(124020001, 124020013))
SEARCH_XOR = 0x1240A000
HOLDOUT_XOR = 0x1240B000
HOLDOUT_WORLDS = 64
BOOTSTRAP_N = 20_000
BOOTSTRAP_SEED = 12_402_001


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def opaque(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def make_game(lexicon, seed: int):
    game = Game.new(lexicon, seed=seed)
    greedy = GreedyAgent()
    for _ in range(4):
        game.apply(greedy.choose(game.public_view()))
    return game


def agent(seed: int, treatment: bool):
    return SearchAgent(
        seed=seed,
        candidates=6,
        trials=4,
        rollout_depth=2,
        rollout_depth_ms_cap=2000.0,
        exact_endgame=True,
        exact_endgame_tile_threshold=6,
        candidate_pool="equity_score_union",
        depth2_inner_eval="score",
        depth2_objective="spread",
        depth2_transition="legacy",
        search_depth2_allocator="uniform",
        pair_trial_samples=treatment,
        search_native_partial_opponent_rack=treatment,
    )


def run_once(game, seed: int, treatment: bool, lexicon):
    search = agent(seed, treatment)
    view = game.public_view(game.turn)
    started_wall, started_cpu = time.perf_counter(), time.process_time()
    move = search.choose(view)
    wall = time.perf_counter() - started_wall
    cpu = time.process_time() - started_cpu
    stats = search.last_stats
    if move is None or stats is None:
        raise ValueError("missing selected move or search statistics")
    clone = copy.deepcopy(game)
    clone.apply(move)
    if stats.depth2_trials_full != 24 or stats.depth2_trials_fallback_depth1 != 0 or stats.depth2_cap_hit:
        raise ValueError("M1240 search did not complete exact 6x4 depth-2 work")
    if treatment and not stats.native_partial_opponent_rack_active:
        raise ValueError("M1240 partial opponent-rack draw did not activate")
    return {
        "key": move.placement_key(),
        "digest": opaque(repr(move)),
        "notation_digest": opaque(notation(view.board, move)),
        "wall_seconds": wall,
        "cpu_seconds": cpu,
        "trials": stats.depth2_trials_full,
        "partial_active": stats.native_partial_opponent_rack_active,
    }


def holdout_regrets(game, selected_keys, seed: int, lexicon):
    view = game.public_view(game.turn)
    roots = _rank_search_candidates(
        __import__("scrabble_engine.moves", fromlist=["generate_plays"]).generate_plays(
            view.board, view.rack, lexicon
        ),
        view,
        candidates=6,
        candidate_pool="equity_score_union",
    )
    keys = [move.placement_key() for move in roots]
    if len(keys) != 6 or len(set(keys)) != 6:
        raise ValueError("M1240 held-out root support is not six unique legal actions")
    if any(key not in keys for key in selected_keys):
        raise ValueError("M1240 selected action is outside its frozen six-root support")
    racks = diagnostic_shared_trial_racks(
        dict(view.unseen), view.opponent_rack_size, HOLDOUT_WORLDS, seed ^ HOLDOUT_XOR
    )
    means = []
    for root in roots:
        values = [
            native_diagnostic_depth2_trial_value(view, root, rack, seed=(seed ^ HOLDOUT_XOR) + i,
                                                  transition="legacy")
            for i, rack in enumerate(racks)
        ]
        if len(values) != HOLDOUT_WORLDS or not all(math.isfinite(value) for value in values):
            raise ValueError("M1240 held-out root value missing/non-finite")
        means.append(statistics.mean(values))
    best = max(means)
    regrets = [best - means[keys.index(key)] for key in selected_keys]
    return {"support": [opaque(repr(key)) for key in keys], "control_regret": regrets[0],
            "candidate_regret": regrets[1], "reduction": regrets[0] - regrets[1],
            "best_mean": best, "control_mean": means[keys.index(selected_keys[0])],
            "candidate_mean": means[keys.index(selected_keys[1])], "worlds": len(racks)}


def interval(values):
    rng = random.Random(BOOTSTRAP_SEED)
    means = sorted(statistics.mean(rng.choices(values, k=len(values))) for _ in range(BOOTSTRAP_N))
    return [means[int(.025 * (BOOTSTRAP_N - 1))], means[int(.975 * (BOOTSTRAP_N - 1))]]


def main():
    if OUT.exists() or STOP.exists():
        raise FileExistsError("M1240 result/stop artifact already exists; refusing rerun")
    started = time.perf_counter()
    lex_path = Path(default_lexicon_path())
    lexicon = get_cached_lexicon(str(lex_path))
    native_site = ROOT / "mitsake" / ".venv" / "Lib" / "site-packages" / "scrabble_native"
    native_extensions = sorted(native_site.glob("scrabble_native*.pyd"))
    if len(native_extensions) != 1:
        raise ValueError("M1240 expected exactly one installed native extension")
    source_paths = [Path(__file__), PREREG, ROOT / "mitsake" / "scrabble_engine" / "agents.py",
                    ROOT / "mitsake" / "scrabble_native" / "src" / "search.rs",
                    native_extensions[0], lex_path]
    source_hashes = {str(p.relative_to(ROOT)): sha(p) for p in source_paths}
    rows = []
    try:
        for seed in SEEDS:
            game = make_game(lexicon, seed)
            view = game.public_view(game.turn)
            position_hash = opaque(json.dumps({"board": view.board.render(),
                                               "rack": "".join(tile.letter for tile in view.rack),
                                               "bag": view.bag_count, "scores": view.scores,
                                               "player": view.player}, sort_keys=True))
            a = run_once(game, seed ^ SEARCH_XOR, False, lexicon)
            a_repeat = run_once(game, seed ^ SEARCH_XOR, False, lexicon)
            b = run_once(game, seed ^ SEARCH_XOR, True, lexicon)
            b_repeat = run_once(game, seed ^ SEARCH_XOR, True, lexicon)
            if a["key"] != a_repeat["key"] or b["key"] != b_repeat["key"]:
                raise ValueError("M1240 same-seed action repeatability failed")
            held = holdout_regrets(game, [a["key"], b["key"]], seed, lexicon)
            rows.append({"position_hash": position_hash, "seed_hash": opaque(str(seed)),
                         "bag_count": view.bag_count, "control_action_hash": a["digest"],
                         "candidate_action_hash": b["digest"], "action_changed": a["key"] != b["key"],
                         "control_wall_seconds": a["wall_seconds"],
                         "candidate_wall_seconds": b["wall_seconds"],
                         "control_cpu_seconds": a["cpu_seconds"],
                         "candidate_cpu_seconds": b["cpu_seconds"], **held})
    except Exception as exc:
        STOP.write_text(json.dumps({"experiment": "M1240", "status": "INTEGRITY_STOP",
                                    "completed_positions": len(rows), "error_type": type(exc).__name__,
                                    "error": str(exc), "source_hashes": source_hashes},
                                   indent=2, sort_keys=True) + "\n", encoding="utf-8")
        raise
    differences = [row["reduction"] for row in rows]
    wall_ratios = [row["candidate_wall_seconds"] / row["control_wall_seconds"] for row in rows]
    result = {"experiment": "M1240", "status": "COMPLETE_FROZEN_POSITION_PRESCREEN",
              "source_hashes": source_hashes, "positions": len(rows), "changed_actions": sum(r["action_changed"] for r in rows),
              "mean_regret_reduction": statistics.mean(differences),
              "bootstrap_95": interval(differences), "wall_geomean_ratio": math.exp(statistics.mean(math.log(x) for x in wall_ratios)),
              "wall_worst_ratio": max(wall_ratios), "cpu_geomean_ratio": math.exp(statistics.mean(math.log(r["candidate_cpu_seconds"] / r["control_cpu_seconds"]) for r in rows)),
              "holdout_worlds_per_root_position": HOLDOUT_WORLDS,
              "bootstrap_replicates": BOOTSTRAP_N, "bootstrap_seed": BOOTSTRAP_SEED,
              "elapsed_seconds": round(time.perf_counter() - started, 3), "per_position_numeric": rows,
              "interpretation_limit": "local frozen-position pre-screen; not whole-game strength"}
    OUT.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({k: result[k] for k in ("positions", "changed_actions", "mean_regret_reduction",
                                              "bootstrap_95", "wall_geomean_ratio", "wall_worst_ratio",
                                              "elapsed_seconds")}, indent=2), flush=True)


if __name__ == "__main__":
    main()
