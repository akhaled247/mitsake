"""M1241: live-budget CRN/partial opponent-rack sampling screen."""
from __future__ import annotations

import copy
import hashlib
import json
import math
import os
import random
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
EXP = Path(__file__).resolve().parent
PREREG = EXP / "M1241_clocked_crn_partial_draw_behavior_preregistration.md"
OUT = EXP / "M1241_clocked_crn_partial_draw_screen_results.json"
STOP = EXP / "M1241_clocked_crn_partial_draw_screen_integrity_stop.json"
PROGRESS = EXP / "M1241_clocked_crn_partial_draw_screen_progress.jsonl"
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

SEEDS = tuple(range(124030001, 124030013))
SEARCH_XOR = 0x1241A000
HOLDOUT_XOR = 0x1241B000
HOLDOUT_WORLDS = 64
BOOTSTRAP_N = 20_000
BOOTSTRAP_SEED = 12_403_001


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_progress(event: dict) -> None:
    with PROGRESS.open("a", encoding="utf-8", newline="\n") as handle:
        handle.write(json.dumps(event, sort_keys=True, allow_nan=False) + "\n")
        handle.flush()
        os.fsync(handle.fileno())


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
    visits = list(stats.depth2_candidate_visits)
    roots = list(stats.depth2_candidate_root_ids)
    generated = _rank_search_candidates(
        __import__("scrabble_engine.moves", fromlist=["generate_plays"]).generate_plays(
            view.board, view.rack, lexicon
        ), view, candidates=6, candidate_pool="equity_score_union"
    )
    if len(roots) < 6 or len(roots) != len(generated) or len(visits) != len(roots) or len(set(roots)) != len(roots):
        raise ValueError("M1241 actual roots do not match the regenerated equity_score_union support size")
    if any(value < 0 or value > 4 for value in visits):
        raise ValueError("M1241 actual root visits outside the four-trial request")
    if stats.depth2_trials_full < 0 or stats.depth2_trials_fallback_depth1 < 0:
        raise ValueError("M1241 negative completed-work counters")
    if sum(visits) != stats.depth2_trials_full + stats.depth2_trials_fallback_depth1:
        raise ValueError("M1241 invalid completed-work counters")
    return {
        "key": move.placement_key(),
        "digest": opaque(repr(move)),
        "notation_digest": opaque(notation(view.board, move)),
        "wall_seconds": wall,
        "cpu_seconds": cpu,
        "trials": stats.depth2_trials_full,
        "fallbacks": stats.depth2_trials_fallback_depth1,
        "root_visits": visits,
        "actual_roots": len(roots),
        "cap_hit": stats.depth2_cap_hit,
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
    if len(keys) < 6 or len(set(keys)) != len(keys):
        raise ValueError("M1241 held-out root support has fewer than six unique legal actions")
    if any(key not in keys for key in selected_keys):
        raise ValueError("M1241 selected action is outside its frozen six-root support")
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
            raise ValueError("M1241 held-out root value missing/non-finite")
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
    if OUT.exists() or STOP.exists() or PROGRESS.exists():
        raise FileExistsError("M1241 result/stop artifact already exists; refusing rerun")
    started = time.perf_counter()
    lex_path = Path(default_lexicon_path())
    lexicon = get_cached_lexicon(str(lex_path))
    native_site = ROOT / "mitsake" / ".venv" / "Lib" / "site-packages" / "scrabble_native"
    native_extensions = sorted(native_site.glob("scrabble_native*.pyd"))
    if len(native_extensions) != 1:
        raise ValueError("M1241 expected exactly one installed native extension")
    source_paths = [Path(__file__), PREREG, ROOT / "mitsake" / "scrabble_engine" / "agents.py",
                    ROOT / "mitsake" / "scrabble_native" / "src" / "search.rs",
                    native_extensions[0], lex_path]
    source_hashes = {str(p.relative_to(ROOT)): sha(p) for p in source_paths}
    rows = []
    active_seed_hash = None
    active_arm = None
    try:
        for position_index, seed in enumerate(SEEDS):
            active_seed_hash = opaque(str(seed))
            game = make_game(lexicon, seed)
            view = game.public_view(game.turn)
            position_hash = opaque(json.dumps({"board": view.board.render(),
                                               "rack": "".join(tile.letter for tile in view.rack),
                                               "bag": view.bag_count, "scores": view.scores,
                                               "player": view.player}, sort_keys=True))
            arms = {}
            order = (("control", False), ("treatment", True)) if position_index % 2 == 0 else (
                ("treatment", True), ("control", False)
            )
            for arm_name, treatment in order:
                active_arm = arm_name
                result = run_once(game, seed ^ SEARCH_XOR, treatment, lexicon)
                arms[arm_name] = result
                write_progress({"event": "arm_complete", "position_hash": position_hash,
                                "seed_hash": active_seed_hash, "arm": active_arm,
                                "action_hash": result["digest"], "wall_seconds": result["wall_seconds"],
                                "cpu_seconds": result["cpu_seconds"], "trials": result["trials"],
                                "root_visits": result["root_visits"],
                                "actual_roots": result["actual_roots"],
                                "fallbacks": result["fallbacks"], "cap_hit": result["cap_hit"],
                                "partial_active": result["partial_active"]})
            a, b = arms["control"], arms["treatment"]
            held = holdout_regrets(game, [a["key"], b["key"]], seed, lexicon)
            row = {"position_hash": position_hash, "seed_hash": active_seed_hash,
                         "bag_count": view.bag_count, "control_action_hash": a["digest"],
                         "candidate_action_hash": b["digest"], "action_changed": a["key"] != b["key"],
                         "control_wall_seconds": a["wall_seconds"],
                         "candidate_wall_seconds": b["wall_seconds"],
                         "control_cpu_seconds": a["cpu_seconds"],
                         "candidate_cpu_seconds": b["cpu_seconds"],
                         "control_trials": a["trials"], "candidate_trials": b["trials"],
                         "control_fallbacks": a["fallbacks"], "candidate_fallbacks": b["fallbacks"],
                         "control_cap_hit": a["cap_hit"], "candidate_cap_hit": b["cap_hit"],
                         "candidate_partial_active": b["partial_active"], **held}
            rows.append(row)
            write_progress({"event": "paired_quality_complete", **row})
            active_arm = None
    except Exception as exc:
        STOP.write_text(json.dumps({"experiment": "M1241", "status": "INTEGRITY_STOP",
                                    "completed_positions": len(rows), "error_type": type(exc).__name__,
                                    "error": str(exc), "active_seed_hash": active_seed_hash,
                                    "active_arm": active_arm, "source_hashes": source_hashes},
                                   indent=2, sort_keys=True) + "\n", encoding="utf-8")
        raise
    differences = [row["reduction"] for row in rows]
    wall_ratios = [row["candidate_wall_seconds"] / row["control_wall_seconds"] for row in rows]
    changed = sum(r["action_changed"] for r in rows)
    ci = interval(differences)
    wall_geomean = math.exp(statistics.mean(math.log(x) for x in wall_ratios))
    wall_worst = max(wall_ratios)
    gates = {"all_positions_and_worlds_complete": len(rows) == 12,
             "partial_draw_active_at_least_10_positions": sum(r["candidate_partial_active"] for r in rows) >= 10,
             "changed_at_least_2_of_12": changed >= 2,
             "mean_regret_gain_at_least_0p25": statistics.mean(differences) >= .25,
             "bootstrap_lower_bound_positive": ci[0] > 0,
             "wall_geomean_at_most_1": wall_geomean <= 1.0,
             "wall_worst_at_most_1p5": wall_worst <= 1.5}
    result = {"experiment": "M1241", "status": "COMPLETE_FROZEN_POSITION_PRESCREEN",
              "source_hashes": source_hashes, "positions": len(rows), "changed_actions": sum(r["action_changed"] for r in rows),
              "mean_regret_reduction": statistics.mean(differences),
              "bootstrap_95": ci, "wall_geomean_ratio": wall_geomean,
              "wall_worst_ratio": wall_worst, "cpu_geomean_ratio": math.exp(statistics.mean(math.log(r["candidate_cpu_seconds"] / r["control_cpu_seconds"]) for r in rows)),
              "gates": gates, "advance": all(gates.values()),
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
