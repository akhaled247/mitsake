"""Retrospective paired-world continuation diagnostic for 18 close leave-one alternatives."""
from __future__ import annotations

from collections import defaultdict
import json
import random
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
from plateau_references import boundary_roots, require, verified_native  # noqa: E402

ROOT = Path(__file__).resolve().parents[4]
sys.path[:0] = [str(ROOT / "mitsake"), str(ROOT / "mitsake" / "scripts")]
import m1381_empirical_wdl_objective as m1381  # noqa: E402
from scrabble_engine.native_bridge import (  # noqa: E402
    native_best_play,
    native_topk_static_equity,
)

WORLD_START = 148800000
NWORLDS = 4
BOOTSTRAP_SEED = 148800123
BOOTSTRAPS = 20_000


def boot_ci(values, seed):
    rng = random.Random(seed)
    n = len(values)
    draws = sorted(statistics.fmean(values[rng.randrange(n)] for _ in range(n))
                   for _ in range(BOOTSTRAPS))
    return [draws[int(0.025 * BOOTSTRAPS) - 1], draws[int(0.975 * BOOTSTRAPS)]]


def finish_greedy(game):
    ply = len(game.history)
    while not game.over and ply < 180:
        view = game.public_view()
        move = native_best_play(view.board, view.rack, view.lexicon).best
        if move is None:
            move = m1381.terminal.static_pick(game)
        game.apply(move)
        ply += 1
    if not game.over:
        raise RuntimeError("greedy continuation exceeded 180 plies")
    return [int(v) for v in game.scores]


def choose_roots():
    roots = []
    for game_index, view, full, equity, top, chosen in boundary_roots():
        k = int(view.bag_count)
        leader = next(iter(top))
        eligible = [a for a in full if len(a) == k - 1
                    and full[a].score >= top[chosen] - 5
                    and equity[a][0] >= equity[leader][0] - 5]
        if not eligible or len(chosen) == k - 1:
            continue
        alt = min(eligible, key=lambda a: (-equity[a][0], a))
        require(chosen != alt, "selected root has no alternative")
        roots.append((game_index, view, full[chosen], full[alt], k, chosen, alt))
    require(len(roots) == 18, f"expected 18 close roots, got {len(roots)}")
    return roots


def main():
    _, _, lex = verified_native()
    m1381.LEXICON = lex
    m1381.terminal.LEXICON = lex
    m1381.terminal.native_topk_static_equity = native_topk_static_equity
    roots = choose_roots()
    static_mp, static_spread, greedy_mp, greedy_spread = [], [], [], []
    rows = []
    for idx, (game_index, view, chosen_move, alt_move, bag, chosen, alt) in enumerate(roots):
        actor = int(view.player)
        world_vals = defaultdict(list)
        for wi in range(NWORLDS):
            wseed = WORLD_START + idx * NWORLDS + wi
            for arm, move in (("chosen", chosen_move), ("alt", alt_move)):
                game = m1381.terminal.make_world(view, wseed)
                game.apply(move)
                scores = m1381.terminal.finish(game, random.Random(wseed ^ 0x4D313438))
                diff = int(scores[actor]) - int(scores[1 - actor])
                mp = 1.0 if diff > 0 else 0.5 if diff == 0 else 0.0
                world_vals["static_" + arm].append((mp, diff))

                game = m1381.terminal.make_world(view, wseed)
                game.apply(move)
                scores = finish_greedy(game)
                diff = int(scores[actor]) - int(scores[1 - actor])
                mp = 1.0 if diff > 0 else 0.5 if diff == 0 else 0.0
                world_vals["greedy_" + arm].append((mp, diff))
        sm = [world_vals["static_alt"][i][0] - world_vals["static_chosen"][i][0]
              for i in range(NWORLDS)]
        ss = [world_vals["static_alt"][i][1] - world_vals["static_chosen"][i][1]
              for i in range(NWORLDS)]
        gm = [world_vals["greedy_alt"][i][0] - world_vals["greedy_chosen"][i][0]
              for i in range(NWORLDS)]
        gs = [world_vals["greedy_alt"][i][1] - world_vals["greedy_chosen"][i][1]
              for i in range(NWORLDS)]
        static_mp.append(statistics.fmean(sm)); static_spread.append(statistics.fmean(ss))
        greedy_mp.append(statistics.fmean(gm)); greedy_spread.append(statistics.fmean(gs))
        rows.append({"root_index": idx, "game_index": int(game_index), "bag": bag,
                     "static_mp_delta": statistics.fmean(sm),
                     "static_spread_delta": statistics.fmean(ss),
                     "greedy_mp_delta": statistics.fmean(gm),
                     "greedy_spread_delta": statistics.fmean(gs)})

    result = {
        "experiment": "leave_one_close_continuation_diagnostic",
        "roots": len(roots),
        "worlds_per_root": NWORLDS,
        "paired_worlds": len(roots) * NWORLDS,
        "static": {
            "mp_delta_mean": statistics.fmean(static_mp),
            "mp_delta_ci95": boot_ci(static_mp, BOOTSTRAP_SEED),
            "spread_delta_mean": statistics.fmean(static_spread),
            "spread_delta_ci95": boot_ci(static_spread, BOOTSTRAP_SEED + 1),
        },
        "greedy": {
            "mp_delta_mean": statistics.fmean(greedy_mp),
            "mp_delta_ci95": boot_ci(greedy_mp, BOOTSTRAP_SEED + 2),
            "spread_delta_mean": statistics.fmean(greedy_spread),
            "spread_delta_ci95": boot_ci(greedy_spread, BOOTSTRAP_SEED + 3),
        },
        "official_seeds_used": False,
        "strength_inference_permitted": False,
        "rows": rows,
    }
    result["advance"] = (result["static"]["mp_delta_mean"] > 0
                         and result["static"]["mp_delta_ci95"][0] > 0
                         and result["greedy"]["mp_delta_mean"] > 0
                         and result["greedy"]["mp_delta_ci95"][0] > 0)
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result["advance"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
