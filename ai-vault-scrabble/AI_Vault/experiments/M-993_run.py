"""M-993 bounded local diagnostic: parallel legacy incremental cross masks."""

from __future__ import annotations

import json
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3] / "mitsake"
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.agents import GreedyAgent, SearchAgent  # noqa: E402
from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.moves import notation  # noqa: E402
VAULT = Path(__file__).resolve().parent
POSITION_SEEDS = (99310007, 99310017, 99310027)
REPEATS = 8
WARMUPS = 1


def greedy_midgame(seed: int, lexicon) -> Game:
    game = Game.new(lexicon, seed=seed)
    a0, a1 = GreedyAgent(), GreedyAgent()
    agents = [a0, a1]
    for _ in range(4):
        seat = game.turn
        move = agents[seat].choose(game.public_view(seat))
        game.apply(move)
    return game


def decide_once(game: Game, *, incremental: bool, seed: int = 0) -> dict:
    import scrabble_native as sn  # noqa: WPS433

    sn.set_parallel_legacy_incremental_cross_masks(bool(incremental))
    view = game.public_view(0)
    agent = SearchAgent(
        seed=seed,
        candidates=12,
        trials=8,
        rollout_depth=2,
        rollout_depth_ms_cap=2500.0,
        candidate_pool="equity_score_union",
        reply_eval="max_score",
        rollout_utility="legacy",
        search_parallel_rollouts=True,
    )
    t0 = time.perf_counter()
    chosen = agent.choose(view)
    wall = time.perf_counter() - t0
    stats = agent.last_stats
    assert stats is not None
    return {
        "incremental": incremental,
        "wall_seconds": wall,
        "notation": notation(view.board, chosen),
        "depth2_trials_full": stats.depth2_trials_full,
        "depth2_trials_fallback_depth1": stats.depth2_trials_fallback_depth1,
        "depth2_cap_hit": stats.depth2_cap_hit,
    }


def main() -> None:
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    _ = lexicon  # initializes native trie via bridge
    positions = []
    for seed in POSITION_SEEDS:
        game = greedy_midgame(seed, lexicon)
        positions.append({"seed": seed, "game": game})

    samples: list[dict] = []
    parity_ok = True
    by_pos: dict[int, list[tuple[float, float]]] = {s: [] for s in POSITION_SEEDS}
    control_walls: list[float] = []
    treat_walls: list[float] = []

    for pos in positions:
        game = pos["game"]
        for _ in range(WARMUPS):
            decide_once(game, incremental=False)
        for rep in range(REPEATS):
            ctrl = decide_once(game, incremental=False, seed=0)
            treat = decide_once(game, incremental=True, seed=0)
            samples.append(
                {"position_seed": pos["seed"], "repeat": rep, "arm": "control", **ctrl}
            )
            samples.append(
                {"position_seed": pos["seed"], "repeat": rep, "arm": "treatment", **treat}
            )
            if (
                ctrl["notation"] != treat["notation"]
                or ctrl["depth2_trials_full"] != treat["depth2_trials_full"]
                or ctrl["depth2_trials_fallback_depth1"]
                != treat["depth2_trials_fallback_depth1"]
                or ctrl["depth2_cap_hit"] != treat["depth2_cap_hit"]
            ):
                parity_ok = False
            by_pos[pos["seed"]].append((treat["wall_seconds"], ctrl["wall_seconds"]))
            control_walls.append(ctrl["wall_seconds"])
            treat_walls.append(treat["wall_seconds"])

    ratios = []
    per_position = {}
    for seed, pairs in by_pos.items():
        if not pairs:
            continue
        pos_ratios = [t / c if c > 0 else float("inf") for t, c in pairs]
        med = statistics.median(pos_ratios)
        per_position[str(seed)] = {
            "median_ratio": med,
            "pairs": len(pairs),
            "ratios": pos_ratios,
        }
        ratios.append(med)

    control_p90 = (
        statistics.quantiles(control_walls, n=10)[8] if len(control_walls) >= 10 else None
    )
    treat_p90 = statistics.quantiles(treat_walls, n=10)[8] if len(treat_walls) >= 10 else None
    pooled_median = statistics.median(ratios) if ratios else None
    p90_regress = None
    if control_p90 and treat_p90 and control_p90 > 0:
        p90_regress = (treat_p90 / control_p90) - 1.0

    gate_latency = (
        pooled_median is not None
        and pooled_median <= 0.95
        and (p90_regress is None or p90_regress <= 0.05)
    )
    verdict = "PASS_SCREEN" if parity_ok and gate_latency else "FAIL_OR_INTEGRITY"

    out = {
        "experiment": "M-993",
        "court": "EX-182_parallel_rollouts",
        "position_seeds": list(POSITION_SEEDS),
        "parity_ok": parity_ok,
        "per_position_median_ratio": per_position,
        "pooled_median_of_position_medians": pooled_median,
        "control_p90_wall": control_p90,
        "treatment_p90_wall": treat_p90,
        "p90_relative_regression": p90_regress,
        "gate_latency_pass": gate_latency,
        "verdict": verdict,
        "samples": samples,
    }
    out_path = VAULT / "M-993_profile.json"
    out_path.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(json.dumps({k: v for k, v in out.items() if k != "samples"}, indent=2))
    if not parity_ok or not gate_latency:
        raise SystemExit(1)


if __name__ == "__main__":
    main()