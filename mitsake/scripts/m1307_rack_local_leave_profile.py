"""M1307: attribute repeated rack-leave evaluation in native equity generation."""
from __future__ import annotations

import hashlib
import json
import statistics
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
sys.path.insert(0, str(ROOT))

from scrabble_engine.agents import SearchAgent
from scrabble_engine.evaluate import remaining_letters
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.m692_public_data import serialize_view
from scrabble_engine.native_bridge import (
    native_best_play, native_best_play_static_equity, native_list_plays,
    native_topk_static_equity,
)

BANDS = ((61, 86), (30, 60), (15, 29))
SEED_START, SEED_END = 13070001, 13070032
PER_BAND = 4
REPS = 18


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def interleaved_times(view) -> dict[str, list[float]]:
    calls = {
        "score": lambda: native_best_play(view.board, view.rack, view.lexicon),
        "equity": lambda: native_best_play_static_equity(view.board, view.rack, view.lexicon),
        "top6": lambda: native_topk_static_equity(view.board, view.rack, view.lexicon, k=6),
    }
    for fn in calls.values():
        for _ in range(3):
            fn()
    values = {name: [] for name in calls}
    schedule = ("score", "equity", "top6", "top6", "equity", "score") * 3
    for name in schedule:
        start = time.perf_counter_ns()
        calls[name]()
        values[name].append((time.perf_counter_ns() - start) / 1e6)
    return values


def sample_views(lexicon) -> tuple[list[dict], float]:
    selected: list[dict] = []
    by_band = [0, 0, 0]
    started = time.perf_counter()
    for seed in range(SEED_START, SEED_END + 1):
        target_band = min(seed - SEED_START, 11) // PER_BAND
        lo, hi = BANDS[target_band]
        game = Game.new(lexicon, seed=seed, endgame_mode="wespa_double")
        agents = {seat: SearchAgent(
            seed=seed * 19 + seat, candidates=6, trials=4, rollout_depth=1,
            reply_eval="max_score", rollout_utility="legacy", exact_endgame=True,
            exact_endgame_tile_threshold=6, reject_score_sacrifice_override=True,
        ) for seat in (0, 1)}
        for ply in range(140):
            if game.over:
                break
            view = game.public_view()
            move = agents[view.player].choose(view)
            if lo <= view.bag_count <= hi and move.kind == "play" and by_band[target_band] < PER_BAND:
                raw = serialize_view(view)
                raw["scores"] = [int(view.scores[view.player]), int(view.scores[1 - view.player])]
                raw["player"] = 0
                selected.append({"seed": seed, "ply": ply, "band": target_band,
                                 "view": raw})
                by_band[target_band] += 1
                break
            game.apply(move)
        if all(count == PER_BAND for count in by_band):
            break
    if by_band != [PER_BAND] * 3:
        raise RuntimeError(f"band coverage failed: {by_band}")
    return selected, time.perf_counter() - started


def profile_position(row: dict, lexicon) -> dict:
    from scripts.m1106_full_game_fixed_action_rollouts import public_view

    view = public_view({"source": "M1307", "seed": row["seed"],
                        "game_index": row["seed"] - SEED_START,
                        "own_index": row["ply"], "result": "development",
                        "view": row["view"]}, lexicon)
    plays = native_list_plays(view.board, view.rack, lexicon)
    if not plays:
        raise RuntimeError("selected play state has no native legal plays")
    rack_counts = Counter("?" if tile.is_blank else tile.letter for tile in view.rack)
    keys = []
    for move in plays:
        leave = remaining_letters(view.rack, move.placements)
        leave_counts = Counter(leave)
        if any(leave_counts[token] > rack_counts[token] for token in leave_counts):
            raise RuntimeError("computed leave is not a physical rack submultiset")
        keys.append(tuple(sorted(leave)))
    unique = set(keys)
    repeated = len(keys) - len(unique)
    max_subset = 1
    for count in rack_counts.values():
        max_subset *= count + 1
    if max_subset > 128:
        raise RuntimeError(f"ordinary rack subset bound violated: {max_subset}")

    times = interleaved_times(view)
    score_times, equity_times, topk_times = times["score"], times["equity"], times["top6"]
    return {
        "seed": row["seed"], "ply": row["ply"], "bag_count": view.bag_count,
        "band": row["band"], "legal_plays": len(plays), "unique_leave_multisets": len(unique),
        "repeated_leave_evaluations": repeated,
        "repeated_fraction": repeated / len(plays), "rack_subset_bound": max_subset,
        "score_only_best_ms_median": statistics.median(score_times),
        "static_equity_best_ms_median": statistics.median(equity_times),
        "static_equity_top6_ms_median": statistics.median(topk_times),
        "static_equity_best_ms_p95": sorted(equity_times)[int(0.95 * (len(equity_times) - 1))],
        "score_only_best_ms_samples": score_times,
        "static_equity_best_ms_samples": equity_times,
        "static_equity_top6_ms_samples": topk_times,
    }


def main() -> int:
    output = EXP / "M1307_rack_local_leave_profile.json"
    if output.exists():
        raise FileExistsError("M1307 profile output exists")
    lex = get_cached_lexicon(default_lexicon_path())
    rows, collection_seconds = sample_views(lex)
    profile_start = time.perf_counter()
    results = [profile_position(row, lex) for row in rows]
    profile_seconds = time.perf_counter() - profile_start
    ratios = [r["static_equity_best_ms_median"] / r["score_only_best_ms_median"]
              for r in results]
    result = {
        "experiment": "M1307", "status": "PROFILE_COMPLETE",
        "states": len(results), "states_by_band": {
            str(band): sum(r["band"] == band for r in results) for band in range(3)},
        "mean_legal_plays": statistics.fmean(r["legal_plays"] for r in results),
        "mean_unique_leave_multisets": statistics.fmean(r["unique_leave_multisets"] for r in results),
        "mean_repeated_fraction": statistics.fmean(r["repeated_fraction"] for r in results),
        "states_repeated_fraction_ge_0_5": sum(r["repeated_fraction"] >= 0.5 for r in results),
        "static_equity_over_score_best_call_ratio_median": statistics.median(ratios),
        "static_equity_over_score_best_call_absolute_ms_median": statistics.median(
            r["static_equity_best_ms_median"] - r["score_only_best_ms_median"] for r in results),
        "instrumentation": "all legal plays enumerated, exact Python rack-submultiset validation, warmed native best/top6 calls",
        "collection_seconds": collection_seconds, "profile_seconds": profile_seconds,
        "source_sha256": sha(Path(__file__).resolve()),
        "native_extension_sha256": sha(next((ROOT / ".venv" / "Lib" / "site-packages" /
                                                "scrabble_native").glob("scrabble_native*.pyd"))),
        "positions": results,
    }
    with output.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(result, stream, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps({key: value for key, value in result.items() if key != "positions"},
                     indent=2), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
